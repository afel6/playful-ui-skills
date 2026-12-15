"""Licence and credit presence in README.md, SOURCES.md and THIRD_PARTY_NOTICES.md, a SOURCES.md entry for every
package a skill's code blocks import, the README sections, the changelog entry for VERSION, and the test files
named in README.md and that entry.

Every rule is a function that returns a list of one-line problems; the tests run it on the real files and on
inline wrong copies.
"""
import datetime
import re
import sys
import unittest

from helpers import ROOT, SKILL_NAMES, SKILLS, list_dir, read_text, rel
from test_repo import AUTHOR, COPYRIGHT

LICENCES = {
    "Apache-2.0": r"\bApache(?:-| License )2\.0\b",
    "MIT": r"\bMIT\b",
    "ISC": r"\bISC\b",
    "BSD-3-Clause": r"\bBSD-3-Clause\b",
    "proprietary": r"\bproprietary\b",
}
UPSTREAMS = (
    ("impeccable", "pbakaus/impeccable", "Apache-2.0", ()),
    ("Emil Kowalski skills", "emilkowalski/skills", "MIT", ()),
    ("alive-web (section-team)", "afel6/section-team", "MIT", ()),
    ("alive-web (Daniel Yerushalmi)", "danielyerushalmi/alive-web", "MIT", ()),
    ("frontend-design", "anthropics/skills", "Apache-2.0", ()),
    ("web-design-guidelines", "vercel-labs/agent-skills", "MIT", ()),
    ("React", "react/react", "MIT", ()),
    ("Motion", "motiondivision/motion", "MIT", ()),
    ("canvas-confetti", "catdad/canvas-confetti", "ISC", ()),
    ("@formkit/auto-animate", "formkit/auto-animate", "MIT", ()),
    ("dotLottie", "LottieFiles/dotlottie-web", "MIT", ()),
    ("lottie-web", "airbnb/lottie-web", "MIT", ()),
    ("FastAPI", "fastapi/fastapi", "MIT", ()),
    ("HTTPX", "encode/httpx", "BSD-3-Clause", ()),
    ("GSAP", "gsap", "proprietary", (r"\bexcluded\b",)),
)
README_SECTIONS = (
    "## What it is", "## What it is not", "## Safe and forbidden zones", "## The skills",
    "## Library decision tree", "## Install", "## Usage", "## Composing with other skills", "## SPEC_LOCK.md",
    "## Tests and CI", "## Contributing", "## Credits", "## Licence",
)
CREDITS = "## Credits"
LICENCE_HEADING = "## Licence"
HEADING_PREFIX = "## "
INSTALL_ADD = "claude plugin marketplace add afel6/playful-ui-skills#v{version}"
INSTALL_PLUGIN = "claude plugin install playful-ui-skills@playful-ui-skills"
CREDITS_PROBLEM = "README.md: needs exactly one '## Credits' section"
DATE_FORMAT = re.compile(r"\d{4}-\d{2}-\d{2}")
TESTS_AND_CI = "## Tests and CI"
TEST_FILE = re.compile(r"^(?:test_\w+\.py|[\w-]+\.test\.mjs)$")
FENCE = re.compile(r"^\s*```\s*([\w+-]*)")
PYTHON_FENCES = {"python", "py"}
JS_IMPORT = re.compile(r"""\bfrom\s+["']([^"']+)["']|\b(?:import|require)\(\s*["']([^"']+)["']|^\s*import\s+["']([^"']+)["']""")
PY_IMPORT = re.compile(r"^\s*(?:from\s+([\w.]+)\s+import\b|import\s+([\w.]+(?:\s+as\s+\w+)?(?:\s*,\s*[\w.]+(?:\s+as\s+\w+)?)*))")
NOT_A_PACKAGE = (".", "/", "node:")  # a local file, or a Node.js built-in named with the node: prefix


def key_pattern(key):
    """A pattern that finds the key as a whole name, ignoring case."""
    return re.compile(r"(?<![\w-])" + re.escape(key) + r"(?![\w-])", re.IGNORECASE)


def sources_blocks(text):
    """Each '- ' bullet at column 0 with the indented, non-blank lines that follow it."""
    blocks, current = [], None
    for line in text.splitlines():
        if line.startswith("- "):
            current = [line]
            blocks.append(current)
        elif current is not None and line.strip() and line[0].isspace():
            current.append(line)
        else:
            current = None
    return ["\n".join(block) for block in blocks]


def _split_headings(text):
    """(text before the first '## ' line, one string per '## ' part)."""
    parts = re.split(r"(?m)^(?=## )", text)
    if text.startswith(HEADING_PREFIX):
        return "", [part for part in parts if part]
    return parts[0], parts[1:]


def notice_blocks(text):
    """One block per '## ' heading, up to the next '## ' heading."""
    return _split_headings(text)[1]


def section(text, heading):
    """The lines after the exact `heading` line up to the next '## ' line; '' when the heading is absent."""
    lines = text.splitlines()
    if heading not in lines:
        return ""
    body = []
    for line in lines[lines.index(heading) + 1:]:
        if line.startswith(HEADING_PREFIX):
            break
        body.append(line)
    return "\n".join(body)


def readme_credit_blocks(text):
    """One block per non-blank line of the Credits section."""
    return [line for line in section(text, CREDITS).splitlines() if line.strip()]


def _extra_words(extra):
    return " and " + " and ".join(repr(re.sub(r"\\b", "", pattern)) for pattern in extra) if extra else ""


def credit_problems(blocks, where):
    """Every upstream must be named by a block that also states its licence (and any extra word)."""
    problems = []
    for label, key, licence, extra in UPSTREAMS:
        named = [block for block in blocks if key_pattern(key).search(block)]
        patterns = [LICENCES[licence], *extra]
        if not named:
            problems.append(f"{where}: {label} is not credited ({key} not found)")
        elif not any(all(re.search(p, block) for p in patterns) for block in named):
            problems.append(f"{where}: {label}: no entry naming {key} states {licence}{_extra_words(extra)}")
    return problems


def readme_credit_problems(readme):
    if readme.splitlines().count(CREDITS) != 1:
        return [CREDITS_PROBLEM]
    return credit_problems(readme_credit_blocks(readme), "README.md")


def author_problems(readme):
    return [] if AUTHOR in readme else [f"README.md: does not name the author {AUTHOR!r}"]


def section_problems(readme):
    lines = readme.splitlines()
    return [f"README.md: missing section {heading!r}" for heading in README_SECTIONS if heading not in lines]


def licence_section_problems(readme):
    body = section(readme, LICENCE_HEADING)
    problems = []
    if not re.search(LICENCES["MIT"], body):
        problems.append("README.md: the Licence section does not state MIT")
    if "LICENSE" not in body:
        problems.append("README.md: the Licence section does not point to LICENSE")
    return problems


def skill_id_problems(readme):
    return [f"README.md: missing skill id playful-ui-skills:{name}"
            for name in SKILL_NAMES if f"playful-ui-skills:{name}" not in readme]


def install_problems(readme, version):
    lines = (INSTALL_ADD.format(version=version), INSTALL_PLUGIN)
    return [f"README.md: missing install line {line!r}" for line in lines if line not in readme]


def notices_header_problems(notices):
    head = _split_headings(notices)[0]
    return [f"THIRD_PARTY_NOTICES.md: header does not contain {needle!r}"
            for needle in ("MIT License", COPYRIGHT) if needle not in head]


def changelog_problems(changelog, version):
    first = next((line for line in changelog.splitlines() if line.startswith(HEADING_PREFIX)), None)
    expected = f"## {version} (YYYY-MM-DD)"
    prefix = f"{HEADING_PREFIX}{version} ("
    if first is not None and first.startswith(prefix) and first.endswith(")"):
        date = first[len(prefix):-1]
        try:
            if DATE_FORMAT.fullmatch(date):
                datetime.date.fromisoformat(date)
                return []
        except ValueError:
            pass
    return [f"CHANGELOG.md: first entry must be {expected!r} with a real date, found {first!r}"]


def first_entry(changelog):
    """The lines of the first '## ' entry, up to the next one; '' when there is none."""
    first = next((line for line in changelog.splitlines() if line.startswith(HEADING_PREFIX)), None)
    return section(changelog, first) if first else ""


def listed_test_problems(text, names, where):
    """Every test file name must appear in the text."""
    return [f"{where}: does not name the test file {name}" for name in names if name not in text]


def package_name(specifier):
    """The npm package of an import specifier ('motion/react' -> 'motion'); None for a local file or built-in."""
    if specifier.startswith(NOT_A_PACKAGE):
        return None
    parts = specifier.split("/")
    return "/".join(parts[:2]) if specifier.startswith("@") else parts[0]


def _python_packages(line):
    match = PY_IMPORT.match(line)
    if not match:
        return set()
    modules = [match.group(1)] if match.group(1) else [part.split()[0] for part in match.group(2).split(",")]
    return {module.split(".")[0] for module in modules} - set(sys.stdlib_module_names) - {""}


def code_block_packages(text):
    """Packages imported or required inside the fenced code blocks of a Markdown text."""
    found, lang = set(), None
    for line in text.splitlines():
        fence = FENCE.match(line)
        if fence:
            lang = None if lang is not None else fence.group(1).lower()
        elif lang in PYTHON_FENCES:
            found |= _python_packages(line)
        elif lang is not None:
            specifiers = (next(group for group in match.groups() if group) for match in JS_IMPORT.finditer(line))
            found |= {name for name in map(package_name, specifiers) if name}
    return found


def package_problems(packages, sources, where):
    """Each package needs a SOURCES.md bullet that names it in backticks and states a licence."""
    blocks = sources_blocks(sources)
    return [f"{where}: package {name} has no SOURCES.md entry that names `{name}` and states a licence"
            for name in sorted(packages)
            if not any(f"`{name}`" in block and any(re.search(p, block) for p in LICENCES.values())
                       for block in blocks)]


class Problems(unittest.TestCase):
    def assertClean(self, problems):
        if problems:
            self.fail("\n".join(problems))


class RealFiles(Problems):
    def test_sources_credit_every_upstream(self):
        self.assertClean(credit_problems(sources_blocks(read_text(ROOT / "SOURCES.md")), "SOURCES.md"))

    def test_notices_credit_every_upstream(self):
        notices = read_text(ROOT / "THIRD_PARTY_NOTICES.md")
        self.assertClean(credit_problems(notice_blocks(notices), "THIRD_PARTY_NOTICES.md"))

    def test_readme_credits_every_upstream(self):
        self.assertClean(readme_credit_problems(read_text(ROOT / "README.md")))

    def test_readme_names_the_author(self):
        self.assertClean(author_problems(read_text(ROOT / "README.md")))

    def test_readme_has_the_required_sections(self):
        readme = read_text(ROOT / "README.md")
        version = read_text(ROOT / "VERSION").strip()
        self.assertClean(section_problems(readme) + skill_id_problems(readme) + install_problems(readme, version))

    def test_readme_licence_section(self):
        self.assertClean(licence_section_problems(read_text(ROOT / "README.md")))

    def test_notices_header_names_mit_and_the_author(self):
        self.assertClean(notices_header_problems(read_text(ROOT / "THIRD_PARTY_NOTICES.md")))

    def test_changelog_entry_for_the_version(self):
        version = read_text(ROOT / "VERSION").strip()
        self.assertClean(changelog_problems(read_text(ROOT / "CHANGELOG.md"), version))

    def test_sources_has_every_package_a_skill_code_block_imports(self):
        sources = read_text(ROOT / "SOURCES.md")
        found, problems = set(), []
        for path in sorted(SKILLS.rglob("*.md")):
            packages = code_block_packages(read_text(path))
            found |= packages
            problems += package_problems(packages, sources, rel(path))
        self.assertTrue(found, "no package import found in any skill code block; the scan read nothing")
        self.assertClean(problems)

    def test_readme_and_changelog_name_every_test_file(self):
        names = [path.name for path in list_dir(ROOT / "scripts" / "tests") if TEST_FILE.match(path.name)]
        self.assertTrue(names, "scripts/tests holds no test file")
        readme = section(read_text(ROOT / "README.md"), TESTS_AND_CI)
        changelog = first_entry(read_text(ROOT / "CHANGELOG.md"))
        self.assertClean(listed_test_problems(readme, names, f"README.md {TESTS_AND_CI!r}")
                         + listed_test_problems(changelog, names, "CHANGELOG.md first entry"))


FIXTURE_VERSION = "0.1.0"
LONG_SPELLING = {"Apache-2.0": "Apache License 2.0", "MIT": "MIT License"}
NO_LICENCE = "unknown"
CONFETTI = "catdad/canvas-confetti"
MOTION = "motiondivision/motion"
HTTPX_ROW = "| HTTPX | https://github.com/encode/httpx | BSD-3-Clause |"


def licence_text(licence, extra, key, drop):
    if key in drop:
        return NO_LICENCE
    return LONG_SPELLING.get(licence, licence) + (", excluded" if extra else "")


def rows(drop=(), skip=()):
    return [(label, key, licence_text(licence, extra, key, drop))
            for label, key, licence, extra in UPSTREAMS if key not in skip]


def sources_text(drop=(), skip=()):
    return "# Sources\n\n" + "".join(
        f"- **{label}**\n  https://github.com/{key}\n  Licence: {text}.\n" for label, key, text in rows(drop, skip))


def notices_text(drop=(), skip=()):
    head = f"# Third-party notices\n\nMIT License\n\n{COPYRIGHT}\n\n"
    return head + "".join(
        f"## {label}\n\nhttps://github.com/{key}\nLicence: {text}\n\n" for label, key, text in rows(drop, skip))


def credit_table(drop=(), skip=()):
    return "| Project | Source | Licence |\n|---|---|---|\n" + "\n".join(
        f"| {label} | https://github.com/{key} | {text} |" for label, key, text in rows(drop, skip))


def readme_text(drop=(), skip=(), bodies=None, drop_heading=None, extra=""):
    defaults = {
        "## What it is": f"By {AUTHOR}.",
        "## The skills": "\n".join(f"- playful-ui-skills:{name}" for name in SKILL_NAMES),
        "## Install": f"{INSTALL_ADD.format(version=FIXTURE_VERSION)}\n{INSTALL_PLUGIN}",
        CREDITS: credit_table(drop, skip),
        LICENCE_HEADING: "MIT. See LICENSE.",
    }
    bodies = {**defaults, **(bodies or {})}
    return "# playful-ui-skills\n\n" + "".join(
        f"{heading}\n\n{bodies.get(heading, '')}\n\n" for heading in README_SECTIONS if heading != drop_heading) + extra


def credit_results(drop=(), skip=()):
    return {
        "sources": credit_problems(sources_blocks(sources_text(drop, skip)), "SOURCES.md"),
        "notices": credit_problems(notice_blocks(notices_text(drop, skip)), "THIRD_PARTY_NOTICES.md"),
        "readme": readme_credit_problems(readme_text(drop, skip)),
    }


class WrongCopies(Problems):
    def test_good_fixtures_pass(self):
        readme = readme_text()
        for name, problems in credit_results().items():
            self.assertEqual(problems, [], name)
        self.assertEqual(author_problems(readme), [])
        self.assertEqual(section_problems(readme), [])
        self.assertEqual(licence_section_problems(readme), [])
        self.assertEqual(skill_id_problems(readme), [])
        self.assertEqual(install_problems(readme, FIXTURE_VERSION), [])
        self.assertEqual(notices_header_problems(notices_text()), [])
        self.assertEqual(changelog_problems(f"# Changelog\n\n## {FIXTURE_VERSION} (2026-12-15)\n", FIXTURE_VERSION), [])

    def test_licence_missing_for_one_upstream(self):
        for name, problems in credit_results(drop=(CONFETTI,)).items():
            self.assertEqual(len(problems), 1, f"{name}: {problems}")
            self.assertIn("canvas-confetti", problems[0], name)

    def test_licence_only_in_the_neighbouring_entry_does_not_count(self):
        for name, problems in credit_results(drop=(MOTION,)).items():
            self.assertEqual(len(problems), 1, f"{name}: {problems}")
            self.assertIn("Motion", problems[0], name)

    def test_upstream_only_in_sources(self):
        notices = credit_problems(notice_blocks(notices_text(skip=(MOTION,))), "THIRD_PARTY_NOTICES.md")
        readme = readme_credit_problems(readme_text(skip=(MOTION,)))
        sources = credit_problems(sources_blocks(sources_text()), "SOURCES.md")
        self.assertEqual(sources, [])
        for problems in (notices, readme):
            self.assertEqual(len(problems), 1, problems)
            self.assertIn("Motion is not credited", problems[0])

    def test_credit_row_outside_the_credits_section(self):
        readme = readme_text(bodies={CREDITS: credit_table(skip=("encode/httpx",)), "## Usage": HTTPX_ROW})
        problems = readme_credit_problems(readme)
        self.assertEqual(len(problems), 1, problems)
        self.assertIn("HTTPX is not credited", problems[0])

    def test_zero_and_two_credits_sections(self):
        self.assertEqual(readme_credit_problems(readme_text(drop_heading=CREDITS)), [CREDITS_PROBLEM])
        self.assertEqual(readme_credit_problems(readme_text(extra=f"{CREDITS}\n\n{HTTPX_ROW}\n")), [CREDITS_PROBLEM])

    def test_wrong_author(self):
        self.assertNotEqual(author_problems(readme_text().replace(AUTHOR, "Someone Else")), [])
        notices = notices_text().replace(COPYRIGHT, "Copyright (c) 2026 Someone Else")
        self.assertNotEqual(notices_header_problems(notices), [])

    def test_notices_header_without_mit(self):
        self.assertNotEqual(notices_header_problems(notices_text().replace("MIT License\n\n", "", 1)), [])

    def test_gsap_without_excluded(self):
        results = {
            "sources": credit_problems(sources_blocks(sources_text().replace("excluded", "included")), "x"),
            "notices": credit_problems(notice_blocks(notices_text().replace("excluded", "included")), "x"),
            "readme": readme_credit_problems(readme_text().replace("excluded", "included")),
        }
        for name, problems in results.items():
            self.assertEqual(len(problems), 1, f"{name}: {problems}")
            self.assertIn("'excluded'", problems[0])

    def test_key_matches_whole_names_only(self):
        longer = sources_text().replace("encode/httpx", "encode/httpx-extra")
        problems = credit_problems(sources_blocks(longer), "SOURCES.md")
        self.assertEqual(len(problems), 1, problems)
        self.assertIn("HTTPX is not credited", problems[0])
        deeper = sources_text().replace("anthropics/skills", "anthropics/skills/tree/main/skills/frontend-design")
        self.assertEqual(credit_problems(sources_blocks(deeper), "SOURCES.md"), [])

    def test_missing_install_section(self):
        problems = section_problems(readme_text(drop_heading="## Install"))
        self.assertEqual(len(problems), 1, problems)
        self.assertIn("## Install", problems[0])

    def test_licence_section_must_say_mit_and_point_to_licence(self):
        for body in ("Apache-2.0. See LICENSE.", "MIT licensed."):
            readme = readme_text(bodies={LICENCE_HEADING: body})
            self.assertNotEqual(licence_section_problems(readme), [], body)

    def test_install_lines(self):
        other_version = readme_text().replace(f"#v{FIXTURE_VERSION}", "#v0.2.0")
        self.assertNotEqual(install_problems(other_version, FIXTURE_VERSION), [])
        no_plugin_line = readme_text().replace(INSTALL_PLUGIN, "")
        self.assertNotEqual(install_problems(no_plugin_line, FIXTURE_VERSION), [])

    def test_missing_skill_id(self):
        readme = readme_text().replace("playful-ui-skills:fastapi-milestones", "fastapi-milestones")
        problems = skill_id_problems(readme)
        self.assertEqual(len(problems), 1, problems)
        self.assertIn("fastapi-milestones", problems[0])

    def test_changelog_entries(self):
        def check(first_line):
            return changelog_problems(f"# Changelog\n\n{first_line}\n\n## 0.0.1 (2026-01-01)\n", FIXTURE_VERSION)
        self.assertEqual(check("## 0.1.0 (2026-12-15)"), [])
        for bad in ("## 0.1.0 (unreleased)", "## 0.2.0 (2026-12-15)", "## 0.1.0 (2026-02-30)",
                    "## 0.1.0 (20261215)"):
            self.assertNotEqual(check(bad), [], bad)

    def test_code_block_packages(self):
        text = "\n".join((
            'import x from "prose-only";',
            "```jsx",
            'import { useState } from "react";',
            'import { m } from "motion/react";',
            'import("@scope/pkg/sub").then(load);',
            'import { a } from "./local.js";',
            'import fs from "node:fs";',
            "```",
            "```python",
            "import threading, httpx as client",
            "from fastapi.testclient import TestClient",
            "from . import sibling",
            "```",
        ))
        self.assertEqual(code_block_packages(text), {"react", "motion", "@scope/pkg", "httpx", "fastapi"})

    def test_package_named_only_inside_another_name_has_no_entry(self):
        sources = "- **Motion (npm package `motion`, imported from `motion/react`)**\n  Licence: MIT.\n"
        self.assertEqual(package_problems({"motion"}, sources, "x"), [])
        problems = package_problems({"motion", "react"}, sources, "x")
        self.assertEqual(len(problems), 1, problems)
        self.assertIn("package react", problems[0])

    def test_package_entry_without_a_licence(self):
        sources = "- **React (npm package `react`)**\n  Status: registry entry read.\n"
        self.assertEqual(len(package_problems({"react"}, sources, "x")), 1)

    def test_test_file_lists(self):
        names = ["test_a.py", "b.test.mjs"]
        self.assertEqual(listed_test_problems("`test_a.py` and `b.test.mjs`", names, "x"), [])
        problems = listed_test_problems("`test_a.py` only", names, "x")
        self.assertEqual(len(problems), 1, problems)
        self.assertIn("b.test.mjs", problems[0])
        changelog = "# Changelog\n\n## 0.2.0 (2026-12-20)\n\n- test_a.py\n\n## 0.1.0 (2026-12-15)\n\n- b.test.mjs\n"
        self.assertEqual(len(listed_test_problems(first_entry(changelog), names, "x")), 1)


if __name__ == "__main__":
    unittest.main()
