"""Tests for the fastapi-milestones checker (milestone_check.py): the shared fixtures at function and CLI level,
the reason each invalid fixture is rejected, and inline byte cases (BOM, encodings, usage, output shape)."""
from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from helpers import ROOT, SKILLS

SCRIPT = SKILLS / "fastapi-milestones" / "scripts" / "milestone_check.py"
FIXTURES = ROOT / "scripts" / "tests" / "fixtures" / "milestones"
BOM = b"\xef\xbb\xbf"
SUBPROCESS_LIMIT_SECONDS = 120
PROBLEM_FIELDS = ("id", "kind", "dedupe_key", "occurred_at", "celebrate")
MILESTONE = {"id": "first-run", "kind": "streak", "dedupe_key": "a:1",
             "occurred_at": "2026-01-02T03:04:05Z", "celebrate": True}
MILESTONE_BYTES = json.dumps(MILESTONE).encode("ascii")
DUPLICATE_CELEBRATE = (b'{"id":"first-run","kind":"streak","dedupe_key":"a:1",'
                       b'"occurred_at":"2026-01-02T03:04:05Z","celebrate":1,"celebrate":true}')

_module = None


def load_checker():
    global _module
    if _module is None:
        if not SCRIPT.is_file():
            raise AssertionError("missing file: " + SCRIPT.relative_to(ROOT).as_posix())
        spec = importlib.util.spec_from_file_location("milestone_check_under_test", SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        _module = module
    return _module


def run_cli(*args):
    """Run the checker as a process on a cp1252 console; returns (exit code, stdout, stderr)."""
    env = dict(os.environ, PYTHONIOENCODING="cp1252", PYTHONUTF8="0", PYTHONDONTWRITEBYTECODE="1")
    # -s, not -I: isolated mode would ignore PYTHONIOENCODING and the console would not be cp1252.
    done = subprocess.run([sys.executable, "-s", str(SCRIPT), *args], env=env, capture_output=True,
                          timeout=SUBPROCESS_LIMIT_SECONDS)
    out = done.stdout.decode("ascii")
    err = done.stderr.decode("ascii")
    assert "Traceback" not in out + err, "traceback in output: " + (out + err)[-300:]
    return done.returncode, out, err


def fixture_files(kind):
    files = sorted((FIXTURES / kind).glob("*.json"))
    assert files, "no fixtures in " + kind
    return files


def judge(raw):
    checker = load_checker()
    return checker.check_document(checker.decode_json(raw))


def lines(text):
    return text.splitlines()


class FixtureTests(unittest.TestCase):
    def test_valid_fixtures_have_no_problems(self):
        for path in fixture_files("valid"):
            with self.subTest(path.name):
                self.assertEqual(judge(path.read_bytes())[1], [])

    def test_invalid_fixtures_have_problems_or_contract_error(self):
        checker = load_checker()
        for path in fixture_files("invalid"):
            with self.subTest(path.name):
                try:
                    problems = judge(path.read_bytes())[1]
                except checker.ContractError:
                    continue
                self.assertTrue(problems)

    def test_valid_fixtures_exit_0_through_the_cli(self):
        for path in fixture_files("valid"):
            with self.subTest(path.name):
                self.assertEqual(run_cli(str(path))[0], 0)

    def test_invalid_fixtures_exit_1_through_the_cli(self):
        for path in fixture_files("invalid"):
            with self.subTest(path.name):
                self.assertEqual(run_cli(str(path))[0], 1)


# (file name prefix, text some problem starts with, or None when the file must raise ContractError)
REASONS = [
    ("id-", "id:"), ("kind-", "kind:"), ("dedupe-key-", "dedupe_key:"), ("occurred-at-", "occurred_at:"),
    ("celebrate-", "celebrate:"), ("missing-key-celebrate", "celebrate:"),
    ("missing-key-occurred-at", "occurred_at:"), ("missing-key-id", "id:"),
    ("body-meta-", "meta:"), ("body-milestone-", "meta.milestone_unlocked"), ("top-level-", "milestone:"),
    ("duplicate-key", None), ("nan-", None), ("infinity-", None), ("negative-infinity-", None),
    ("not-json-", None),
]


class FixtureReasonTests(unittest.TestCase):
    def test_each_invalid_fixture_is_rejected_for_its_own_rule(self):
        checker = load_checker()
        for path in fixture_files("invalid"):
            for prefix, start in REASONS:
                if not path.name.startswith(prefix):
                    continue
                with self.subTest(path.name):
                    if start is None:
                        with self.assertRaises(checker.ContractError):
                            judge(path.read_bytes())
                    else:
                        problems = judge(path.read_bytes())[1]
                        self.assertTrue(any(p.startswith(start) for p in problems), problems)
                        if prefix.startswith("missing-key-"):
                            self.assertTrue(any("missing" in p for p in problems), problems)
                break

    def test_extra_keys_are_named_with_quotes(self):
        for name, key in (("extra-key-user-email", '"user_email"'), ("extra-key-message", '"message"')):
            with self.subTest(name):
                problems = judge((FIXTURES / "invalid" / (name + ".json")).read_bytes())[1]
                self.assertTrue(any(key in p and "unexpected" in p for p in problems), problems)


class InlineInputTests(unittest.TestCase):
    def write(self, name, data):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / name
        path.write_bytes(data)
        return str(path)

    def code_for(self, data):
        return run_cli(self.write("in.json", data))[0]

    def assert_error(self, *args):
        code, out, err = run_cli(*args)
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertEqual(len(lines(err)), 1, err)
        self.assertTrue(err.startswith("error:"), err)

    def test_duplicate_key_with_valid_last_value_exits_1(self):
        self.assertEqual(self.code_for(DUPLICATE_CELEBRATE), 1)

    def test_duplicate_key_inside_body_milestone_exits_1(self):
        body = b'{"meta":{"milestone_unlocked":' + DUPLICATE_CELEBRATE + b"}}"
        self.assertEqual(self.code_for(body), 1)

    def test_one_bom_is_accepted(self):
        self.assertEqual(self.code_for(BOM + MILESTONE_BYTES), 0)
        self.assertEqual(self.code_for(BOM + b'{"meta":{"milestone_unlocked":null}}'), 0)

    def test_bom_then_invalid_milestone_exits_1(self):
        self.assertEqual(self.code_for(BOM + b"{}"), 1)

    def test_two_boms_exit_1(self):
        self.assertEqual(self.code_for(BOM + BOM + MILESTONE_BYTES), 1)

    def test_bom_only_and_whitespace_only_exit_1(self):
        self.assertEqual(self.code_for(BOM), 1)
        self.assertEqual(self.code_for(b" \n\t "), 1)

    def test_unreadable_bytes_exit_2(self):
        for name, data in (("empty", b""), ("garbage", b"\xff\xfe\x00\x81 garbage"),
                           ("latin1-id", MILESTONE_BYTES.replace(b"first-run", b"first\xe9run")),
                           ("utf16", json.dumps(MILESTONE).encode("utf-16"))):
            with self.subTest(name):
                self.assert_error(self.write(name + ".json", data))

    def test_missing_path_directory_and_non_ascii_name_exit_2(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.assert_error(str(Path(tmp.name) / "nope.json"))
        self.assert_error(tmp.name)
        self.assert_error(str(Path(tmp.name) / "اختبار-é.json"))
        # A newline in the path is escaped, so the error stays one stderr line.
        self.assert_error(str(Path(tmp.name) / "no\nsuch.json"))

    def test_deeply_nested_json_exits_2_with_one_line(self):
        self.assert_error(self.write("deep.json", b"[" * 100000 + b"]" * 100000))

    def test_body_without_milestone_passes(self):
        self.assertEqual(self.code_for(b'{"data":1}'), 0)
        self.assertEqual(self.code_for(b'{"meta":{}}'), 0)

    def test_empty_object_reports_every_field(self):
        code, out, _ = run_cli(self.write("e.json", b"{}"))
        self.assertEqual(code, 1)
        problems = lines(out)
        self.assertEqual(len(problems), 5, out)
        self.assertTrue(all(p.startswith("invalid:") for p in problems), out)
        for field in PROBLEM_FIELDS:
            self.assertTrue(any(p.startswith("invalid: " + field + ":") for p in problems), (field, out))

    def test_values_are_never_echoed(self):
        bad = dict(MILESTONE, id="someone@example.com")
        code, out, err = run_cli(self.write("m.json", json.dumps(bad).encode("ascii")))
        self.assertEqual(code, 1)
        self.assertNotIn("someone@example.com", out + err)

    def test_key_with_newline_stays_on_one_ascii_line(self):
        raw = json.dumps(dict(MILESTONE, **{"ключ\n x": 1})).encode("ascii")
        code, out, _ = run_cli(self.write("k.json", raw))
        self.assertEqual(code, 1)
        self.assertEqual(len(lines(out)), len(judge(raw)[1]))


class UsageAndOutputTests(unittest.TestCase):
    def path_for(self, data):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "in.json"
        path.write_bytes(data)
        return str(path)

    def test_bad_usage_exits_2(self):
        path = self.path_for(MILESTONE_BYTES)
        for args in ((), ("--nope",), (path, path), ("--self-test", path), ("--self-test", "--json")):
            with self.subTest(args=args[:1]):
                self.assertEqual(run_cli(*args)[0], 2)

    def test_self_test_prints_one_line(self):
        code, out, _ = run_cli("--self-test")
        self.assertEqual(code, 0)
        self.assertEqual(len(lines(out)), 1, out)

    def test_ok_output_is_one_line_starting_ok(self):
        code, out, _ = run_cli(self.path_for(MILESTONE_BYTES))
        self.assertEqual(code, 0)
        self.assertEqual(len(lines(out)), 1)
        self.assertTrue(out.startswith("ok:"), out)

    def test_json_output_for_each_input_class(self):
        cases = (
            (MILESTONE_BYTES, 0, True, "milestone"),
            (b'{"meta":{"milestone_unlocked":null}}', 0, True, "body"),
            (b"{}", 1, False, "milestone"),
            (DUPLICATE_CELEBRATE, 1, False, None),
        )
        for data, exit_code, ok, kind in cases:
            with self.subTest(kind=kind, ok=ok):
                code, out, _ = run_cli(self.path_for(data), "--json")
                self.assertEqual(code, exit_code)
                doc = json.loads(out)
                self.assertEqual((doc["ok"], doc["input"]), (ok, kind))
                self.assertEqual(bool(doc["problems"]), not ok)

    def test_json_output_for_unreadable_input_is_only_a_stderr_line(self):
        code, out, err = run_cli(self.path_for(b""), "--json")
        self.assertEqual((code, out), (2, ""))
        self.assertTrue(err.startswith("error:"), err)


if __name__ == "__main__":
    unittest.main()
