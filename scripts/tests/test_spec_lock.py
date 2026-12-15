"""Checks that SPEC_LOCK.md still holds the captured research body byte for byte."""
import hashlib
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
START = b"<!-- SPEC_LOCK BODY START -->\n```text\n"
END = b"\n```\n<!-- SPEC_LOCK BODY END -->\n"
START_MARK = b"<!-- SPEC_LOCK BODY START -->"
END_MARK = b"<!-- SPEC_LOCK BODY END -->"
BODY_SHA256 = "240e956912b332ae3690ee4eac689c1a6cb448242edf1746135b27ef8dad1c49"
STRIPPED_SHA256 = "e7c557f6126f5319a13894f87672a0a85454a9100c57cc5e97cd81cd52872fe0"
PUBLIC_URL = "https://share.gemini.google/oQjtMPjZ0LZ1"
RESOLVED_URL = "https://gemini.google.com/share/a6deb07f70334faadb4d3c3ce40943d7"
RETRIEVED = "2026-12-15"
METHOD_WORDS = ("innerText", "headless Microsoft Edge", "DevTools protocol")
LOCAL_PATH = re.compile(
    r"(?<![A-Za-z])[A-Za-z]:[\\/]|[\\/](?:Users|home)[\\/]|~[\\/]|\.team[\\/]|AppData",
    re.I,
)


def local_paths(text: str) -> list[str]:
    """Return absolute or machine-local path forms found in text."""
    return LOCAL_PATH.findall(text)


def _header_problems(header: bytes) -> list[str]:
    try:
        text = header.decode("utf-8")
    except UnicodeDecodeError as exc:
        return [f"header: not UTF-8 ({exc})"]
    needed = [PUBLIC_URL, RESOLVED_URL, RETRIEVED, BODY_SHA256, STRIPPED_SHA256, *METHOD_WORDS]
    return [f"header: missing {item!r}" for item in needed if item not in text]


def _body_problems(body: bytes) -> list[str]:
    out: list[str] = []
    if hashlib.sha256(body).hexdigest() != BODY_SHA256:
        out.append("body sha256: body bytes differ from the captured body")
    try:
        text = body.decode("utf-8")
    except UnicodeDecodeError as exc:
        out.append(f"utf-8: body is not valid UTF-8 ({exc})")
        return out
    stripped = "".join(text.split()).encode("utf-8")
    if hashlib.sha256(stripped).hexdigest() != STRIPPED_SHA256:
        out.append("stripped sha256: body text differs from the captured text")
    return out


def problems(data: bytes) -> list[str]:
    """Return every way the file breaks the lock rules (empty list = intact)."""
    if data.count(START_MARK) != 1 or data.count(END_MARK) != 1:
        return ["marker: START and END markers must each occur exactly once"]
    if data.count(START) != 1 or not data.endswith(END):
        return ["layout: fence layout wrong or content after the END marker line"]
    at = data.index(START)
    body = data[at + len(START): len(data) - len(END)]
    out = _body_problems(body)
    out += _header_problems(data[:at])
    out += [f"local path: {m!r}" for m in local_paths(data.decode("utf-8", errors="replace"))]
    return out


def _real() -> bytes:
    return (ROOT / "SPEC_LOCK.md").read_bytes()


def _has(found: list[str], keyword: str) -> bool:
    return any(f"[{keyword}]" in p or p.startswith(keyword + ":") for p in found)


class RealFile(unittest.TestCase):
    def test_real_file_is_intact(self) -> None:
        self.assertEqual(problems(_real()), [])


class WrongCopies(unittest.TestCase):
    def setUp(self) -> None:
        self.data = _real()
        self.at = self.data.index(START) + len(START)
        self.end_at = len(self.data) - len(END)
        self.body = self.data[self.at:self.end_at]

    def _with_body(self, body: bytes) -> bytes:
        return self.data[:self.at] + body + self.data[self.end_at:]

    def _expect(self, data: bytes, keyword: str) -> None:
        found = problems(data)
        self.assertTrue(_has(found, keyword), f"{keyword!r} not in {found}")

    def test_trailing_space_removed(self) -> None:
        lines = self.body.split(b"\n")
        idx = next(i for i, ln in enumerate(lines) if ln.endswith((b" ", b"\t")))
        lines[idx] = lines[idx].rstrip(b" \t")
        self._expect(self._with_body(b"\n".join(lines)), "body sha256")

    def test_body_crlf(self) -> None:
        self._expect(self._with_body(self.body.replace(b"\n", b"\r\n")), "body sha256")

    def test_whole_file_crlf(self) -> None:
        self._expect(self.data.replace(b"\n", b"\r\n"), "layout")

    def test_extra_newline_after_end(self) -> None:
        self._expect(self.data + b"\n", "layout")

    def test_duplicate_start_marker(self) -> None:
        self._expect(START_MARK + b"\n" + self.data, "marker")

    def test_one_body_character_changed(self) -> None:
        self.assertIn(b"Playful", self.body)
        self._expect(self._with_body(self.body.replace(b"Playful", b"playful", 1)), "body sha256")

    def _with_header(self, old: str, new: str) -> bytes:
        header = self.data[:self.data.index(START)].decode("utf-8")
        self.assertIn(old, header)
        rest = self.data[self.data.index(START):]
        return header.replace(old, new, 1).encode("utf-8") + rest

    def test_header_without_resolved_url(self) -> None:
        self._expect(self._with_header(RESOLVED_URL, ""), "header")

    def test_header_without_date(self) -> None:
        self._expect(self._with_header(RETRIEVED, ""), "header")

    def test_header_without_method_word(self) -> None:
        self._expect(self._with_header("DevTools protocol", ""), "header")

    def test_header_with_windows_path(self) -> None:
        self._expect(self._with_header("## Rule", "C:\\Users\\someone\\notes.txt\n## Rule"), "local path")

    def test_header_with_home_path(self) -> None:
        self._expect(self._with_header("## Rule", "/home/someone/x\n## Rule"), "local path")


class LocalPaths(unittest.TestCase):
    def test_allowed_forms(self) -> None:
        for text in ("https://share.gemini.google/x", ".agents/skills/adding-playful-ui/",
                     ".claude/skills/", "/api/v1/ui/easter-egg"):
            self.assertEqual(local_paths(text), [], text)

    def test_local_forms(self) -> None:
        for text in ("C:/Users/x", "D:\\work", "~/notes", ".team/notes"):
            self.assertTrue(local_paths(text), text)


if __name__ == "__main__":
    unittest.main()
