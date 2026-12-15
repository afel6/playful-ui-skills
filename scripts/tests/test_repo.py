"""Repo checks: plugin manifests, VERSION and LICENSE, the four skill folders, SKILL.md frontmatter and size,
skill.yaml, the references layout and the CI workflow.

Every rule is a function that returns its problems, or raises AssertionError with one line on a malformed file;
the tests run it on the real tree and on fixtures.
"""
import os
import re
import tempfile
import unittest
from pathlib import Path

from helpers import ROOT, SKILL_NAMES, SKILLS, frontmatter, key_values, list_dir, read_json, read_text, rel

PLUGIN = "playful-ui-skills"
AUTHOR = "Abdalraouf Alkabir"
LICENCE_ID = "MIT"
REPOSITORY = "https://github.com/afel6/playful-ui-skills"
CATEGORY = "design"
COPYRIGHT = f"Copyright (c) 2026 {AUTHOR}"
MIT_GRANT = "Permission is hereby granted, free of charge, to any person obtaining a copy"
MIT_NOTICE = ("The above copyright notice and this permission notice shall be included in all copies or "
              "substantial portions of the Software.")
VERSION_FORMAT = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+")
FRONTMATTER_KEYS = ["description", "license", "name"]
YAML_KEYS = ["name", "title", "description", "category", "include_in_prompt"]
MAX_DESCRIPTION_CHARS = 400
MAX_BODY_CHARS = 20_000
TOC_NEEDED_OVER_LINES = 100
TOC_WITHIN_FIRST_LINES = 10
TOC_HEADING = re.compile(r"[\s#/*<!-]*(?:table of )?contents:?\s*(?:-->|\*/)?\s*", re.IGNORECASE)
TOC_ITEM = re.compile(r"[\s#/*<!]*(?:-|[0-9]+\.)\s+\S.*")
PINNED_ACTION = re.compile(r"[\w.-]+/[\w.-]+(?:/[\w./-]+)?@[0-9a-f]{40}")
CHECKER_REPO = "repository: afel6/afel6-ai-engineering-skills"
CHECKER_REF = re.compile(r"^\s+ref: [0-9a-f]{40}$", re.MULTILINE)
CLAUDE_PIN = re.compile(r'claude: \["[0-9]+\.[0-9]+\.[0-9]+"\]')
TESTS_JOB_NEEDS = (
    re.compile(r'os: ubuntu-latest, python: "3\.13"'),
    re.compile(r'os: windows-latest, python: "3\.13"'),
    re.compile(r'os: macos-latest, python: "3\.13"'),
    re.compile(r'os: ubuntu-latest, python: "3\.10"'),
    re.compile(r"uses: actions/setup-node@\S+.*\n\s+with:\n\s+node-version: lts/\*"),
    re.compile(r"run: (?:python -m )?pip install -r scripts/tests/requirements\.txt$", re.MULTILINE),
    re.compile(r"run: python -I -m unittest discover -s scripts/tests -v$", re.MULTILINE),
    re.compile(r"run: node --test scripts/tests/guards\.test\.mjs$", re.MULTILINE),
)
CHECKER_JOB_NEEDS = (
    re.compile(r"os: \[ubuntu-latest, windows-latest\]"),
    re.compile(r"shell: bash"),
    re.compile(r"for d in skills/\*/; do"),
)
VALIDATE_COMMAND = 'run: npx -y "@anthropic-ai/claude-code@${{ matrix.claude }}" plugin validate . --strict'


def version_of(text):
    """The x.y.z in VERSION, which may end with one newline; anything else is a failure."""
    value = text[:-1] if text.endswith("\n") else text
    if not VERSION_FORMAT.fullmatch(value):
        raise AssertionError(f"VERSION must hold x.y.z, not {value!r}")
    return value


def plugin_problems(plugin, version):
    if not isinstance(plugin, dict):
        return ["plugin.json is not a JSON object"]
    expected = {"name": PLUGIN, "version": version, "license": LICENCE_ID, "repository": REPOSITORY}
    problems = [f"plugin.json {key} is {plugin.get(key)!r}, not {value!r}"
                for key, value in expected.items() if plugin.get(key) != value]
    author = plugin.get("author")
    if not isinstance(author, dict) or author.get("name") != AUTHOR:
        problems.append(f"plugin.json author is {author!r}, not {{'name': {AUTHOR!r}}}")
    return problems


def marketplace_problems(market, version):
    if not isinstance(market, dict):
        return ["marketplace.json is not a JSON object"]
    problems = []
    if market.get("name") != PLUGIN:
        problems.append(f"marketplace.json name is {market.get('name')!r}, not {PLUGIN!r}")
    owner = market.get("owner")
    if not isinstance(owner, dict) or owner.get("name") != AUTHOR:
        problems.append(f"marketplace.json owner is {owner!r}, not {{'name': {AUTHOR!r}}}")
    metadata = market.get("metadata")
    plugins = market.get("plugins")
    if not isinstance(plugins, list) or len(plugins) != 1 or not isinstance(plugins[0], dict):
        return problems + [f"marketplace.json plugins must list exactly one plugin object, not {plugins!r}"]
    entry = plugins[0]
    expected = {"name": PLUGIN, "source": "./", "category": CATEGORY}
    problems += [f"marketplace.json plugin {key} is {entry.get(key)!r}, not {value!r}"
                 for key, value in expected.items() if entry.get(key) != value]
    for where, holder in (("version", market), ("metadata version", metadata), ("plugin version", entry)):
        if isinstance(holder, dict) and "version" in holder and holder["version"] != version:
            problems.append(f"marketplace.json {where} is {holder['version']!r}, not VERSION {version!r}")
    if isinstance(entry.get("license"), str) and entry["license"] != LICENCE_ID:
        problems.append(f"marketplace.json plugin license is {entry['license']!r}, not {LICENCE_ID!r}")
    return problems


def licence_problems(text):
    """LICENSE carries the author's copyright line and the MIT grant and notice sentences (line wrapping ignored)."""
    flat = " ".join(text.split())
    return [f"LICENSE does not contain {needle!r}" for needle in (COPYRIGHT, MIT_GRANT, MIT_NOTICE)
            if needle not in flat]


def frontmatter_problems(name, text):
    """Frontmatter keys, name, licence and description length, and the body length of one SKILL.md."""
    keys, values, body = frontmatter(text, f"skills/{name}/SKILL.md")
    problems = []
    if sorted(keys) != FRONTMATTER_KEYS:
        problems.append(f"frontmatter keys are {keys}, not exactly name, description and license once each")
    if values.get("name") != name:
        problems.append(f"frontmatter name is {values.get('name')!r}, not the folder name {name!r}")
    if values.get("license") != LICENCE_ID:
        problems.append(f"frontmatter license is {values.get('license')!r}, not {LICENCE_ID!r}")
    description = values.get("description", "")
    if not 1 <= len(description) <= MAX_DESCRIPTION_CHARS:
        problems.append(f"description is {len(description)} characters; it must be 1 to {MAX_DESCRIPTION_CHARS}")
    if len(body) > MAX_BODY_CHARS:
        problems.append(f"body is {len(body)} characters; the limit is {MAX_BODY_CHARS}")
    return problems


def skill_yaml_problems(name, yaml_text, skill_md_text):
    """skill.yaml holds the five keys in order, with SKILL.md's name and description."""
    where = f"skills/{name}/skill.yaml"
    keys, values = key_values(yaml_text.splitlines(), where)
    _, front, _ = frontmatter(skill_md_text, f"skills/{name}/SKILL.md")
    problems = []
    if keys != YAML_KEYS:
        problems.append(f"{where} keys are {keys}, not {YAML_KEYS}")
    for key in ("name", "description"):
        if values.get(key) != front.get(key):
            problems.append(f"{where} {key} differs from SKILL.md")
    for key in ("title", "category"):
        if not values.get(key, "").strip():
            problems.append(f"{where} {key} is empty")
    if values.get("include_in_prompt") not in ("true", "false"):
        problems.append(f"{where} include_in_prompt is {values.get('include_in_prompt')!r}, not true or false")
    return problems


def starts_with_toc(lines):
    """One of the first lines reads 'Contents' (after heading or comment marks) and a list item follows it."""
    for index, line in enumerate(lines[:TOC_WITHIN_FIRST_LINES]):
        if TOC_HEADING.fullmatch(line):
            following = [later for later in lines[index + 1:] if later.strip()]
            return bool(following) and TOC_ITEM.fullmatch(following[0]) is not None
    return False


def reference_problems(skill_dir, skill_md_text):
    """references/ holds files only, each named in SKILL.md; one over 100 lines starts with a table of contents."""
    refs = skill_dir / "references"
    if not os.path.lexists(refs):
        return []
    problems = []
    for path in list_dir(refs):
        if os.path.isdir(path):
            problems.append(f"{rel(path)} is a folder; references stay one level deep")
        elif f"references/{path.name}" not in skill_md_text:
            problems.append(f"{rel(path)} is not named in SKILL.md as references/{path.name}")
        else:
            lines = read_text(path).splitlines()
            if len(lines) > TOC_NEEDED_OVER_LINES and not starts_with_toc(lines):
                problems.append(f"{rel(path)} has {len(lines)} lines and does not start with a table of contents")
    return problems


def ci_jobs(text):
    """{job id: its text} for the top-level jobs map of a workflow (job ids indented two spaces)."""
    jobs, current, inside = {}, None, False
    for line in text.split("\n"):
        if not line.startswith(" ") and line.strip():
            inside, current = line.rstrip() == "jobs:", None
            continue
        job = re.fullmatch(r"  ([A-Za-z0-9_-]+):\s*", line) if inside else None
        if job:
            current = jobs.setdefault(job.group(1), [])
        elif current is not None:
            current.append(line)
    return {name: "\n".join(lines) for name, lines in jobs.items()}


def ci_problems(text):
    """The workflow runs every job command, on every platform, with every action pinned to a commit."""
    problems = [f"action not pinned to a commit: {use}"
                for use in re.findall(r"uses:\s*(\S+)", text) if not PINNED_ACTION.fullmatch(use)]
    jobs = ci_jobs(text)
    for job in ("tests", "skill-build-standard", "plugin-validate"):
        if job not in jobs:
            problems.append(f"ci.yml has no {job} job")
    tests, checker, validate = (jobs.get(job, "") for job in ("tests", "skill-build-standard", "plugin-validate"))
    problems += [f"tests job lacks {need.pattern!r}" for need in TESTS_JOB_NEEDS if not need.search(tests)]
    problems += [f"skill-build-standard job lacks {need.pattern!r}"
                 for need in CHECKER_JOB_NEEDS if not need.search(checker)]
    if CHECKER_REPO not in checker or not CHECKER_REF.search(checker):
        problems.append("skill-build-standard must check out the checker repo at a 40-character commit")
    runs = [line for line in checker.split("\n") if "skill-build-check.py" in line]
    if len(runs) != 1 or not re.search(r'python -I "[^"]+/scripts/skill-build-check\.py" "\$\{d%/\}" --repo \.(?:\s|$)',
                                       runs[0]):
        problems.append(f"skill-build-standard must run the checker once per skill with --repo ., not {runs}")
    for flag in ("--only", "--strict"):
        if flag in checker:
            problems.append(f"skill-build-standard must not use {flag}")
    if VALIDATE_COMMAND not in validate or not CLAUDE_PIN.search(validate):
        problems.append("plugin-validate must run the pinned claude-code plugin validate . --strict")
    return problems


class Manifests(unittest.TestCase):
    def test_version_file(self):
        version_of(read_text(ROOT / "VERSION"))

    def test_plugin_manifest(self):
        version = version_of(read_text(ROOT / "VERSION"))
        self.assertEqual(plugin_problems(read_json(ROOT / ".claude-plugin" / "plugin.json"), version), [])

    def test_marketplace_manifest(self):
        version = version_of(read_text(ROOT / "VERSION"))
        self.assertEqual(marketplace_problems(read_json(ROOT / ".claude-plugin" / "marketplace.json"), version), [])

    def test_licence_file(self):
        self.assertEqual(licence_problems(read_text(ROOT / "LICENSE")), [])


class BuiltSkills(unittest.TestCase):
    """Each test fails, naming the skill, until that skill is built."""

    def test_exactly_the_four_skill_folders(self):
        found = [p.name for p in list_dir(SKILLS) if os.path.isdir(p)] if os.path.isdir(SKILLS) else []
        missing = [name for name in SKILL_NAMES if name not in found]
        extra = [name for name in found if name not in SKILL_NAMES]
        self.assertEqual((missing, extra), ([], []), f"skills/ is missing {missing} and has extra {extra}")

    def test_skill_files_exist(self):
        for name in SKILL_NAMES:
            for file_name in ("SKILL.md", "skill.yaml"):
                with self.subTest(skill=name, file=file_name):
                    path = SKILLS / name / file_name
                    self.assertTrue(os.path.isfile(path), f"{rel(path)} is missing: skill {name} is not built yet")

    def test_frontmatter_and_body(self):
        for name in SKILL_NAMES:
            with self.subTest(skill=name):
                self.assertEqual(frontmatter_problems(name, read_text(SKILLS / name / "SKILL.md")), [])

    def test_skill_yaml(self):
        for name in SKILL_NAMES:
            with self.subTest(skill=name):
                skill_md = read_text(SKILLS / name / "SKILL.md")
                yaml_text = read_text(SKILLS / name / "skill.yaml")
                self.assertEqual(skill_yaml_problems(name, yaml_text, skill_md), [])

    def test_references(self):
        for name in SKILL_NAMES:
            with self.subTest(skill=name):
                skill_md = read_text(SKILLS / name / "SKILL.md")
                self.assertEqual(reference_problems(SKILLS / name, skill_md), [])


class Workflow(unittest.TestCase):
    def test_ci_workflow(self):
        self.assertEqual(ci_problems(read_text(ROOT / ".github" / "workflows" / "ci.yml")), [])


def skill_md(description="Demo skill.", body="Body.\n", extra="", name="demo", license_line="license: MIT\n"):
    return f"---\nname: {name}\ndescription: {description}\n{license_line}{extra}---\n{body}"


def skill_yaml(description="Demo skill.", **replace):
    lines = {"name": '"demo"', "title": '"Demo"', "description": f'"{description}"', "category": '"Design"',
             "include_in_prompt": "true"}
    lines.update(replace)
    return "\n".join(f"{key}: {value}" for key, value in lines.items()) + "\n"


MIT_TEXT = (
    f"{COPYRIGHT}\n\n"
    "Permission is hereby granted, free of charge, to any person obtaining a\n"
    "copy of this software and associated documentation files (the \"Software\"), to deal in the Software\n"
    "without restriction.\n\n"
    "The above copyright notice and this permission notice shall be included in all\n"
    "copies or substantial portions of the Software.\n")


def plugin_fixture(**changes):
    plugin = {"name": PLUGIN, "version": "0.1.0", "license": "MIT", "repository": REPOSITORY,
              "author": {"name": AUTHOR}}
    plugin.update(changes)
    return plugin


def market_fixture(entry_changes=None, **changes):
    entry = {"name": PLUGIN, "description": "d", "source": "./", "category": "design"}
    entry.update(entry_changes or {})
    market = {"name": PLUGIN, "owner": {"name": AUTHOR}, "plugins": [entry]}
    market.update(changes)
    return market


def lines_file(count, first=()):
    """`count` lines of text starting with `first`, as file text."""
    lines = list(first) + [f"line {i}" for i in range(count - len(first))]
    return "\n".join(lines) + "\n"


class RuleFixtures(unittest.TestCase):
    """Each rule runs on small fixtures; every failing case names the wrong implementation it catches."""

    def assert_problem(self, problems, word):
        self.assertNotEqual(problems, [])
        self.assertIn(word, str(problems))

    def test_version_of(self):
        self.assertEqual(version_of("0.1.0"), "0.1.0")
        self.assertEqual(version_of("0.1.0\n"), "0.1.0")
        # catches: accepting two-part versions, a v prefix, extra newlines, spaces or pre-release suffixes
        for bad in ("0.1", "v0.1.0", "0.1.0\n\n", " 0.1.0", "0.1.0-rc1"):
            with self.subTest(bad=bad), self.assertRaises(AssertionError) as cm:
                version_of(bad)
            self.assertIn("VERSION", str(cm.exception))

    def test_plugin_problems(self):
        self.assertEqual(plugin_problems(plugin_fixture(), "0.1.0"), [])
        cases = {  # wrong implementation caught -> (changes, word in the message)
            "plugin.json version 0.1 accepted": ({"version": "0.1"}, "version"),
            "any licence accepted": ({"license": "Apache-2.0"}, "license"),
            "author as a bare string accepted": ({"author": AUTHOR}, "author"),
            "any author name accepted": ({"author": {"name": "Raouf"}}, "author"),
            "any repository accepted": ({"repository": "https://github.com/other/repo"}, "repository"),
        }
        for label, (changes, word) in cases.items():
            with self.subTest(label):
                self.assert_problem(plugin_problems(plugin_fixture(**changes), "0.1.0"), word)
        # catches: crashing or passing when the file holds a list
        self.assert_problem(plugin_problems([], "0.1.0"), "plugin.json")

    def test_marketplace_problems(self):
        self.assertEqual(marketplace_problems(market_fixture(), "0.1.0"), [])
        # catches: rejecting a version equal to VERSION
        self.assertEqual(marketplace_problems(market_fixture({"version": "0.1.0"}), "0.1.0"), [])
        cases = {
            "any owner accepted": (market_fixture(owner={"name": "Raouf"}), "owner"),
            "two plugin entries accepted": (market_fixture(plugins=[market_fixture()["plugins"][0]] * 2), "plugins"),
            "source '.' accepted": (market_fixture({"source": "."}), "source"),
            "any category accepted": (market_fixture({"category": "security"}), "category"),
            "entry version 0.1 accepted": (market_fixture({"version": "0.1"}), "version"),
        }
        for label, (market, word) in cases.items():
            with self.subTest(label):
                self.assert_problem(marketplace_problems(market, "0.1.0"), word)

    def test_licence_problems(self):
        self.assertEqual(licence_problems(MIT_TEXT), [])
        self.assertEqual(licence_problems("The MIT License (MIT)\n\n" + MIT_TEXT), [])
        apache = "Apache License\nVersion 2.0, January 2004\n\nLicensed under the Apache License, Version 2.0\n"
        isc = (f"ISC License\n\n{COPYRIGHT}\n\nPermission to use, copy, modify, and/or distribute this software "
               "for any purpose with or without fee is hereby granted.\n")
        other = MIT_TEXT.replace(COPYRIGHT, "Copyright (c) 2025 Someone Else")
        cases = {  # wrong implementation caught
            "any text with a licence header accepted": (apache, "Permission is hereby granted"),
            "ISC text accepted": (isc, "Permission is hereby granted"),
            "any copyright holder accepted": (other, "Copyright (c) 2026"),
        }
        for label, (text, word) in cases.items():
            with self.subTest(label):
                self.assert_problem(licence_problems(text), word)

    def test_frontmatter_fields(self):
        self.assertEqual(frontmatter_problems("demo", skill_md()), [])
        cases = {
            "extra key accepted": (skill_md(extra="compatibility: React 18/19\n"), "compatibility"),
            "repeated name key accepted": (skill_md(extra="name: demo\n"), "keys"),
            "missing license accepted": (skill_md(license_line=""), "license"),
            "other licence accepted": (skill_md(license_line="license: Apache-2.0\n"), "license"),
            "name unlike the folder accepted": (skill_md(name="other"), "folder name"),
            "empty description accepted": (skill_md(description=""), "description"),
            "401-char description accepted": (skill_md(description="d" * 401), "description"),
        }
        for label, (text, word) in cases.items():
            with self.subTest(label):
                self.assert_problem(frontmatter_problems("demo", text), word)
        # catches: counting the quotes, or refusing exactly 400 characters
        self.assertEqual(frontmatter_problems("demo", skill_md(description="d" * 400)), [])
        self.assertEqual(frontmatter_problems("demo", skill_md(description='"' + "d" * 400 + '"')), [])

    def test_frontmatter_body_and_structure(self):
        self.assertEqual(frontmatter_problems("demo", skill_md(body="x" * 20_000)), [])
        self.assert_problem(frontmatter_problems("demo", skill_md(body="x" * 20_001)), "body")
        # catches: counting UTF-8 bytes instead of characters
        self.assertEqual(frontmatter_problems("demo", skill_md(body="é" * 20_000)), [])
        # catches: counting the whole file instead of the body
        self.assertEqual(frontmatter_problems("demo", skill_md(description="d" * 300, body="x" * 20_000)), [])
        with self.assertRaises(AssertionError) as cm:  # catches: accepting a block that never closes
            frontmatter_problems("demo", "---\nname: demo\ndescription: d\nlicense: MIT\n")
        self.assertIn("closed", str(cm.exception))
        with self.assertRaises(AssertionError) as cm:  # catches: stripping a BOM before reading
            frontmatter_problems("demo", "\ufeff" + skill_md())
        self.assertIn("---", str(cm.exception))

    def test_skill_yaml_problems(self):
        md = skill_md()
        self.assertEqual(skill_yaml_problems("demo", skill_yaml(), md), [])
        good = skill_yaml().split("\n")
        swapped = "\n".join([good[1], good[0]] + good[2:])
        cases = {
            "keys in any order accepted": (swapped, "keys"),
            "missing include_in_prompt accepted": ("\n".join(good[:4]) + "\n", "keys"),
            "sixth key accepted": (skill_yaml() + 'extra: "x"\n', "keys"),
            "description unlike SKILL.md accepted": (skill_yaml(description="Other."), "description"),
            "include_in_prompt: yes accepted": (skill_yaml(include_in_prompt="yes"), "include_in_prompt"),
            "empty title accepted": (skill_yaml(title='""'), "title"),
        }
        for label, (text, word) in cases.items():
            with self.subTest(label):
                self.assert_problem(skill_yaml_problems("demo", text, md), word)

    def make_refs(self, root, files, md_text="See references/x.md.\n"):
        for name, text in files.items():
            path = root / "references" / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8", newline="\n")
        return reference_problems(root, md_text)

    def test_reference_layout(self):
        with tempfile.TemporaryDirectory() as tmp:
            # catches: failing when there is no references folder
            self.assertEqual(reference_problems(Path(tmp), "no references"), [])
        with tempfile.TemporaryDirectory() as tmp:
            problems = self.make_refs(Path(tmp), {"a/b.md": "x\n"})
            self.assert_problem(problems, "is a folder")  # catches: allowing nested folders
            self.assertIn(str(Path("references") / "a"), " ".join(problems))
        with tempfile.TemporaryDirectory() as tmp:
            problems = self.make_refs(Path(tmp), {"x.md": "x\n"}, "nothing named")
            self.assert_problem(problems, "x.md")  # catches: not checking the file is named in SKILL.md
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(self.make_refs(Path(tmp), {"x.md": lines_file(100)}), [])  # catches: limit of 99

    def test_reference_contents(self):
        md_toc = ["# Patterns", "", "## Contents", "- [Zones](#zones)"]
        mjs_toc = ["// Contents:", "// - prefersReducedMotion"]
        late = ["filler"] * 49 + ["## Contents", "- [Zones](#zones)"]
        cases = {  # (file name, lines) -> passes?
            "no contents at 101 lines is accepted": ("x.md", [], False),
            "markdown contents": ("x.md", md_toc, True),
            "contents in a .mjs comment": ("x.mjs", mjs_toc, True),
            "contents heading on line 50 is accepted (contents anywhere)": ("x.md", late, False),
            "prose after the heading is accepted": ("x.md", ["## Contents", "Some prose here"], False),
            "'* item' after the heading is accepted": ("x.md", ["## Contents", "* item"], False),
        }
        for label, (name, first, passes) in cases.items():
            with self.subTest(label), tempfile.TemporaryDirectory() as tmp:
                problems = self.make_refs(Path(tmp), {name: lines_file(101, first)}, f"See references/{name}.")
                if passes:
                    self.assertEqual(problems, [])
                else:
                    self.assert_problem(problems, "table of contents")

    def test_reads_fail_with_one_line(self):
        def fails(call, word):
            with self.assertRaises(AssertionError) as cm:
                call()
            self.assertIs(type(cm.exception), AssertionError)  # catches: UnicodeDecodeError, JSONDecodeError
            self.assertIn(word, str(cm.exception))

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "SKILL.md").write_bytes(b"---\nname: \xff\n")
            fails(lambda: read_text(root / "SKILL.md"), "not valid UTF-8")
            (root / "dir" / "SKILL.md").mkdir(parents=True)
            fails(lambda: read_text(root / "dir" / "SKILL.md"), "folder")
            fails(lambda: read_text(root / "missing.md"), "is missing")
            (root / "bad.json").write_text("{bad", encoding="utf-8", newline="\n")
            fails(lambda: read_json(root / "bad.json"), "not valid JSON")
            (root / "bom.json").write_text("\ufeff{}", encoding="utf-8", newline="\n")
            fails(lambda: read_json(root / "bom.json"), "JSON")  # catches: stripping a BOM
            fails(lambda: list_dir(root / "nowhere"), "cannot be listed")

    def test_ci_problems(self):
        text = read_text(ROOT / ".github" / "workflows" / "ci.yml")
        self.assertEqual(ci_problems(text), [])
        pin = "actions/checkout@11d5960a326750d5838078e36cf38b85af677262"
        ref = CHECKER_REF.search(text).group(0).strip()
        cases = {  # wrong implementation caught -> (old, new)
            "tag-pinned action accepted": (pin, "actions/checkout@v4"),
            "--only on the checker line accepted": ("--repo . ||", "--repo . --only SBC-01 ||"),
            "--strict on the checker line accepted": ("--repo . ||", "--repo . --strict ||"),
            "checker on one platform accepted": ("os: [ubuntu-latest, windows-latest]", "os: [ubuntu-latest]"),
            "guard tests run on a folder accepted": ("node --test scripts/tests/guards.test.mjs",
                                                     "node --test scripts/tests/"),
            "Python 3.10 row missing accepted": ('          - { os: ubuntu-latest, python: "3.10" }\n', ""),
            "checker without bash accepted": ("        shell: bash\n", ""),
            "checker on a branch accepted": (ref, "ref: main"),
            "claude version 'latest' accepted": ('claude: ["2.1.345"]', 'claude: ["latest"]'),
            "plugin validate without --strict accepted": ("plugin validate . --strict", "plugin validate ."),
            "renamed plugin-validate job accepted": ("  plugin-validate:", "  validate:"),
        }
        for label, (old, new) in cases.items():
            with self.subTest(label):
                self.assertIn(old, text)
                self.assertNotEqual(ci_problems(text.replace(old, new)), [])


if __name__ == "__main__":
    unittest.main()
