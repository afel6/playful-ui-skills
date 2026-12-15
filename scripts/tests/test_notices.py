"""Licence and credit presence in README.md, SOURCES.md and THIRD_PARTY_NOTICES.md, the README sections, and the
changelog entry for VERSION.

Every rule is a function that returns a list of one-line problems; the tests run it on the real files and on
inline wrong copies.
"""
import datetime
import re
import unittest

from helpers import ROOT, SKILL_NAMES, read_text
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


if __name__ == "__main__":
    unittest.main()
