"""The FastAPI milestone example: the one python block in references/fastapi-example.md is run as an app and
every reply is held against the milestone checker.

Each test names the wrong implementation it catches. fastapi and httpx are required: a missing install fails
the tests, it never skips them.
"""
from __future__ import annotations

import importlib.util
import re
import threading
import unittest

from helpers import SKILLS, read_text

EXAMPLE_MD = SKILLS / "fastapi-milestones" / "references" / "fastapi-example.md"
CHECKER_PY = SKILLS / "fastapi-milestones" / "scripts" / "milestone_check.py"
PYTHON_BLOCK = re.compile(r"^```python\n(.*?)^```$", re.M | re.S)
ENDPOINT = "/api/v1/setup/complete"
OTHER_USER = "another-user"
CONCURRENT_REQUESTS = 8
CHECK_WINDOW_S = 2
THREAD_JOIN_LIMIT_S = 120
BARRIER_LIMIT_S = 60
INSTALL_HINT = "fastapi and httpx are required: python -m pip install -r scripts/tests/requirements.txt"
UNDECLARED_IMPORT = re.compile(r"^\s*(from|import)\s+(pydantic|starlette|sqlalchemy)\b", re.M)


def example_source() -> str:
    blocks = PYTHON_BLOCK.findall(read_text(EXAMPLE_MD))
    assert len(blocks) == 1, f"{EXAMPLE_MD.name} must hold exactly one python block, found {len(blocks)}"
    return blocks[0]


def require_fastapi():
    try:
        # httpx first: without it fastapi.testclient raises RuntimeError, not ImportError.
        import httpx  # noqa: F401
        from fastapi.testclient import TestClient
    except ImportError:
        raise AssertionError(INSTALL_HINT) from None
    return TestClient


def fresh_example() -> dict:
    namespace: dict = {"__name__": "fastapi_example"}
    exec(compile(example_source(), str(EXAMPLE_MD), "exec"), namespace)
    return namespace


def load_checker():
    assert CHECKER_PY.is_file(), f"missing file: {CHECKER_PY.name}"
    spec = importlib.util.spec_from_file_location("milestone_check", CHECKER_PY)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def assert_passes_checker(test: unittest.TestCase, response) -> None:
    checker = load_checker()
    kind, problems = checker.check_document(checker.decode_json(response.content))
    test.assertEqual((kind, problems), ("body", []))


class RaceWindowSet(set):
    """A set whose membership test reads first and then waits for a second request to arrive before it
    answers, so an unguarded check-then-insert lets two requests both act on "absent"."""

    def __init__(self, window: threading.Barrier):
        super().__init__()
        self._window = window

    def __contains__(self, item) -> bool:
        present = set.__contains__(self, item)
        try:
            self._window.wait(timeout=CHECK_WINDOW_S)
        except threading.BrokenBarrierError:
            pass
        return present


class FastApiExample(unittest.TestCase):
    def setUp(self):
        self.client_class = require_fastapi()
        self.ns = fresh_example()
        self.client = self.client_class(self.ns["app"])

    def complete(self):
        return self.client.post(ENDPOINT)

    def test_first_completion_unlocks_the_milestone(self):
        # Wrong: the endpoint never sets meta.milestone_unlocked, or sets a different kind.
        response = self.complete()
        self.assertEqual(response.status_code, 200)
        milestone = response.json()["meta"]["milestone_unlocked"]
        self.assertIsNotNone(milestone)
        self.assertEqual(milestone["kind"], "setup-complete")
        self.assertIs(milestone["celebrate"], True)
        assert_passes_checker(self, response)

    def test_repeat_by_the_same_user_unlocks_nothing(self):
        # Wrong: no dedupe, so every completion celebrates again.
        self.complete()
        response = self.complete()
        self.assertEqual(response.status_code, 200)
        self.assertIsNone(response.json()["meta"]["milestone_unlocked"])
        assert_passes_checker(self, response)

    def test_another_user_still_unlocks_after_the_demo_user(self):
        # Wrong: dedupe keyed on dedupe_key alone, not on (user_id, dedupe_key).
        self.complete()
        app = self.ns["app"]
        app.dependency_overrides[self.ns["get_current_user"]] = lambda: OTHER_USER
        self.addCleanup(app.dependency_overrides.clear)
        response = self.complete()
        self.assertIsNotNone(response.json()["meta"]["milestone_unlocked"])
        assert_passes_checker(self, response)

    def test_concurrent_first_completions_unlock_once(self):
        # Wrong: check and insert are not in one critical section under awarded_lock. With the lock only one
        # request is ever inside the membership check, so the 2-party barrier breaks once after
        # CHECK_WINDOW_S and every later check answers at once; without the lock two requests read "absent"
        # and meet inside the check, so both insert and both unlock.
        self.ns["awarded"] = RaceWindowSet(threading.Barrier(2))
        start = threading.Barrier(CONCURRENT_REQUESTS)
        responses: list = []
        errors: list = []
        guard = threading.Lock()

        def worker():
            try:
                client = self.client_class(self.ns["app"])
                start.wait(timeout=BARRIER_LIMIT_S)
                response = client.post(ENDPOINT)
                with guard:
                    responses.append(response)
            except BaseException as error:
                with guard:
                    errors.append(error)

        threads = [threading.Thread(target=worker) for _ in range(CONCURRENT_REQUESTS)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(timeout=THREAD_JOIN_LIMIT_S)
        self.assertFalse([t for t in threads if t.is_alive()], "a request thread did not finish")
        self.assertEqual(errors, [])
        self.assertEqual(len(responses), CONCURRENT_REQUESTS)
        for response in responses:
            self.assertEqual(response.status_code, 200)
            assert_passes_checker(self, response)
        unlocked = [r for r in responses if r.json()["meta"]["milestone_unlocked"] is not None]
        self.assertEqual(len(unlocked), 1)


class FastApiExampleDoc(unittest.TestCase):
    def test_doc_states_the_multi_worker_limit(self):
        # Wrong: the doc silently implies the in-memory set works across workers.
        text = read_text(EXAMPLE_MD)
        for needed in ("unique constraint", "(user_id, dedupe_key)", "threading.Lock", "playful-ui-skills:playful-ui"):
            self.assertIn(needed, text)

    def test_block_imports_only_the_listed_packages(self):
        # Wrong: the example pulls in a package outside the skill's source list.
        found = UNDECLARED_IMPORT.findall(example_source())
        self.assertEqual(found, [])


if __name__ == "__main__":
    unittest.main()
