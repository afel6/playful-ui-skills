"""Checks docs/TRACEABILITY.md: complete requirement IDs, valid rows, real files and anchors."""
import re
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / "docs" / "TRACEABILITY.md"
START_LINE = "<!-- matrix:start -->"
END_LINE = "<!-- matrix:end -->"
HEADER = ["ID", "Requirement", "Source", "Owner", "File", "Anchor", "Test", "Status", "Note"]
EXPECTED_IDS = [f"SL-{n:02d}" for n in range(1, 78)] + [f"BR-{n:02d}" for n in range(1, 53)]
STATUSES = {"planned", "done", "deviation", "blocked"}
OWNERS = {"1", "2", "3", "4", "5"}
SPEC_LOCK_LINES = 677
DEVIATION_DECISIONS = {"D1", "D2", "D3", "D4", "D5", "D7", "D8", "D9", "D10", "D11", "D12"}
CELLS = len(HEADER)
SEPARATOR = re.compile(r"^[|\-: ]+$")
REQUIRED = ["ID", "Requirement", "Source", "Owner", "File", "Anchor", "Test", "Status"]


def _unwrap(value: str) -> str:
    if len(value) >= 2 and value.startswith("`") and value.endswith("`") and value.count("`") == 2:
        return value[1:-1]
    return value


def _cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip()[1:-1].split("|")]


def parse_matrix(text: str) -> tuple[list[str], list[list[str]], list[str]]:
    """Return (header, rows, problems) read from the matrix block."""
    lines = text.splitlines()
    starts = [i for i, ln in enumerate(lines) if ln.strip() == START_LINE]
    ends = [i for i, ln in enumerate(lines) if ln.strip() == END_LINE]
    if len(starts) != 1 or len(ends) != 1 or ends[0] < starts[0]:
        return [], [], ["parse: matrix markers must each occur exactly once, start first"]
    table = [ln for ln in lines[starts[0] + 1:ends[0]] if ln.startswith("|")]
    if len(table) < 2:
        return [], [], ["parse: matrix has no header and separator"]
    problems: list[str] = []
    if not SEPARATOR.match(table[1].strip()):
        problems.append("parse: second table line is not a separator")
    parsed: list[list[str]] = []
    for ln in table[:1] + table[2:]:
        if not (ln.strip().startswith("|") and ln.strip().endswith("|")):
            problems.append(f"parse: line does not start and end with '|': {ln[:60]}")
        elif len(_cells(ln)) != CELLS:
            problems.append(f"parse: {len(_cells(ln))} cells instead of {CELLS}: {ln[:60]}")
        else:
            parsed.append(_cells(ln))
    return parsed[0] if parsed else [], parsed[1:], problems


def defined_decisions(text: str) -> set[str]:
    """Return decision IDs defined as '- **Dn**' lines outside the matrix."""
    found: set[str] = set()
    inside = False
    for ln in text.splitlines():
        if ln.strip() == START_LINE:
            inside = True
        elif ln.strip() == END_LINE:
            inside = False
        elif not inside:
            m = re.match(r"^- \*\*(D\d+)\*\*", ln)
            if m:
                found.add(m.group(1))
    return found


def id_problems(ids: list[str], expected: list[str]) -> list[str]:
    """Report duplicate, missing and unknown IDs."""
    out = [f"duplicate: {i}" for i in sorted({i for i in ids if ids.count(i) > 1})]
    out += [f"missing: {i}" for i in expected if i not in ids]
    out += [f"unknown: {i}" for i in dict.fromkeys(ids) if i not in expected]
    return out


def _source_problem(rid: str, source: str) -> list[str]:
    if rid.startswith("SL-"):
        nums = [int(n) for n in re.findall(r"L(\d+)", source)]
        if not nums or any(not 1 <= n <= SPEC_LOCK_LINES for n in nums):
            return [f"{rid}: [source] needs L1..L{SPEC_LOCK_LINES} line numbers"]
    elif rid.startswith("BR-") and not re.search(r"§\d", source):
        return [f"{rid}: [source] needs a § reference"]
    return []


def _file_problem(rid: str, file: str) -> list[str]:
    if file.startswith("external: "):
        return []
    bad = (file.startswith(("/", "\\")) or re.match(r"^[A-Za-z]:", file)
           or ".." in re.split(r"[\\/]", file))
    return [f"{rid}: [file] must be external or a relative path: {file}"] if bad else []


def _status_problems(rid: str, status: str, note: str, decisions: set[str]) -> list[str]:
    if status == "deviation":
        named = re.findall(r"\bD\d+\b", note)
        if not re.search(r"§\d", note) or not named or any(d not in decisions for d in named):
            return [f"{rid}: [deviation] note needs a § reference and defined D numbers"]
    if status == "blocked" and not note:
        return [f"{rid}: [blocked] note must say why"]
    return []


def _done_problems(rid: str, file: str, anchor: str, test: str, root: Path) -> list[str]:
    out: list[str] = []
    if anchor == "pending":
        out.append(f"{rid}: [anchor] done row has a pending anchor")
    if file.startswith("external: "):
        if not test.startswith("run: "):
            out.append(f"{rid}: [test] external file needs a 'run: ' test")
    else:
        target = root / file
        if not target.is_file():
            out.append(f"{rid}: [file] missing {file}")
        elif anchor != "pending" and anchor not in target.read_text(encoding="utf-8"):
            out.append(f"{rid}: [anchor] {anchor!r} not found in {file}")
    if test.startswith("scripts/tests/") and not (root / test.split("::")[0]).is_file():
        out.append(f"{rid}: [test] missing {test}")
    return out


def row_problems(rows: list[list[str]], decisions: set[str], root: Path) -> list[str]:
    """Return every rule a row breaks; each message starts with the row ID."""
    out: list[str] = []
    for row in rows:
        rid, _, source, owner, file, anchor, test, status, note = (
            _unwrap(c) if i in (4, 5, 6) else c for i, c in enumerate(row))
        empties = [n for n, v in zip(REQUIRED, row[:8]) if not v]
        out += [f"{rid}: [empty] {n}" for n in empties]
        if status not in STATUSES:
            out.append(f"{rid}: [status] {status!r}")
        if owner not in OWNERS:
            out.append(f"{rid}: [owner] {owner!r}")
        out += _source_problem(rid, source)
        if not test.startswith(("run: ", "scripts/tests/")):
            out.append(f"{rid}: [test] must start with 'run: ' or 'scripts/tests/'")
        out += _file_problem(rid, file)
        out += _status_problems(rid, status, note, decisions)
        if status == "done":
            out += _done_problems(rid, file, anchor, test, root)
    return out


def _row(**kw: str) -> list[str]:
    base = {"ID": "SL-01", "Requirement": "r", "Source": "L3", "Owner": "1", "File": "a.md",
            "Anchor": "pending", "Test": "run: x", "Status": "planned", "Note": ""}
    base.update(kw)
    return [base[k] for k in HEADER]


def _doc_text() -> str:
    return DOC.read_text(encoding="utf-8")


class RealDoc(unittest.TestCase):
    def setUp(self) -> None:
        self.text = _doc_text()
        self.header, self.rows, self.parse = parse_matrix(self.text)

    def test_header(self) -> None:
        self.assertEqual(self.header, HEADER)

    def test_parse(self) -> None:
        self.assertEqual(self.parse, [])

    def test_ids(self) -> None:
        self.assertEqual(id_problems([r[0] for r in self.rows], EXPECTED_IDS), [])

    def test_rows(self) -> None:
        self.assertEqual(row_problems(self.rows, defined_decisions(self.text), ROOT), [])

    def test_decisions_defined(self) -> None:
        self.assertLessEqual({f"D{n}" for n in range(1, 14)}, defined_decisions(self.text))

    def test_deviations_named_in_rows(self) -> None:
        named: set[str] = set()
        for r in self.rows:
            if r[7] == "deviation":
                named.update(re.findall(r"\bD\d+\b", r[8]))
        self.assertLessEqual(DEVIATION_DECISIONS, named)


class IdRules(unittest.TestCase):
    def test_missing(self) -> None:
        self.assertTrue(any("missing" in p for p in id_problems(EXPECTED_IDS[1:], EXPECTED_IDS)))

    def test_duplicate(self) -> None:
        self.assertTrue(any("duplicate" in p for p in id_problems(EXPECTED_IDS + ["SL-01"], EXPECTED_IDS)))

    def test_unknown(self) -> None:
        self.assertTrue(any("unknown" in p for p in id_problems(EXPECTED_IDS + ["SL-78"], EXPECTED_IDS)))


class RowRules(unittest.TestCase):
    D = {"D3", "D8"}

    def check(self, row: list[str], keyword: str, root: Path = ROOT) -> None:
        found = row_problems([row], self.D, root)
        self.assertTrue(any(f"[{keyword}]" in p for p in found), f"{keyword} not in {found}")

    def test_valid_planned(self) -> None:
        self.assertEqual(row_problems([_row()], self.D, ROOT), [])

    def test_status(self) -> None:
        self.check(_row(Status="in progress"), "status")

    def test_empty_fields(self) -> None:
        for key in ("Owner", "File", "Anchor", "Test"):
            self.check(_row(**{key: ""}), "empty")

    def test_owner(self) -> None:
        self.check(_row(Owner="frontend"), "owner")

    def test_sources(self) -> None:
        self.check(_row(Source="§3.1"), "source")
        self.check(_row(Source="L678"), "source")
        self.check(_row(Source="L0"), "source")
        self.check(_row(ID="BR-01", Source="L12"), "source")

    def test_test_prefix(self) -> None:
        self.check(_row(Test="test_repo.py"), "test")

    def test_file_forms(self) -> None:
        self.check(_row(File="C:/x/SKILL.md"), "file")
        self.check(_row(File="../x"), "file")

    def test_deviation_notes(self) -> None:
        self.check(_row(Status="deviation", Note="D3: named only"), "deviation")
        self.check(_row(Status="deviation", Note="§2 wins"), "deviation")
        self.check(_row(Status="deviation", Note="§2 wins, D99"), "deviation")
        self.assertEqual(row_problems([_row(Status="deviation", Note="§2 wins, D3")], self.D, ROOT), [])

    def test_blocked(self) -> None:
        self.check(_row(Status="blocked"), "blocked")


class DoneRows(unittest.TestCase):
    def run_in_temp(self, row: list[str], keyword: str | None) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "SPEC.md").write_text("hello anchor text\n", encoding="utf-8")
            (root / "scripts" / "tests").mkdir(parents=True)
            (root / "scripts" / "tests" / "test_ok.py").write_text("", encoding="utf-8")
            found = row_problems([row], set(), root)
        if keyword is None:
            self.assertEqual(found, [])
        else:
            self.assertTrue(any(f"[{keyword}]" in p for p in found), f"{keyword} not in {found}")

    def good(self, **kw: str) -> list[str]:
        base = {"Status": "done", "File": "SPEC.md", "Anchor": "anchor text",
                "Test": "scripts/tests/test_ok.py::A"}
        return _row(**{**base, **kw})

    def test_valid_done(self) -> None:
        self.run_in_temp(self.good(), None)

    def test_backticks_unwrapped(self) -> None:
        self.run_in_temp(_row(Status="done", File="`SPEC.md`", Anchor="`anchor text`",
                              Test="`scripts/tests/test_ok.py`"), None)

    def test_missing_file(self) -> None:
        self.run_in_temp(self.good(File="nope.md"), "file")

    def test_missing_anchor(self) -> None:
        self.run_in_temp(self.good(Anchor="absent words"), "anchor")

    def test_pending_anchor(self) -> None:
        self.run_in_temp(self.good(Anchor="pending"), "anchor")

    def test_missing_test_file(self) -> None:
        self.run_in_temp(self.good(Test="scripts/tests/test_gone.py"), "test")

    def test_external_with_file_test(self) -> None:
        self.run_in_temp(self.good(File="external: x"), "test")


class ParseRules(unittest.TestCase):
    def test_eight_cells(self) -> None:
        doc = f"{START_LINE}\n| " + " | ".join(HEADER) + " |\n|" + "---|" * 9 + \
              "\n| a | b | c | d | e | f | g | h |\n" + END_LINE + "\n"
        _, _, found = parse_matrix(doc)
        self.assertTrue(any("8 cells" in p for p in found), found)


if __name__ == "__main__":
    unittest.main()
