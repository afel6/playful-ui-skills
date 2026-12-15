"""Every website-easter-eggs recipe, the Motion one included, reads the site's opt-in flag.

Motion and every egg run only on websites that opted in (brief: Motion only for opted-in websites; the
recipes file: "Every recipe below reads this constant"). A recipe that loads Motion or an egg without
reading the flag in its code (an import or a comment alone does not count) fails here, and so does each
function that renders Motion (LazyMotion, MotionConfig or an m. element) without reading the flag itself.
"""
from __future__ import annotations

import re
import unittest

from helpers import SKILLS, read_text

RECIPES_MD = SKILLS / "website-easter-eggs" / "references" / "recipes.md"
FLAG = "EASTER_EGGS_ENABLED"
FLAG_SECTION = "Opt-in flag"
SECTION = re.compile(r"^## (.+)$", re.M)
FENCE = re.compile(r"^[ \t]*```[^\n]*\n(.*?)^[ \t]*```[ \t]*$", re.M | re.S)
NOT_A_READ = re.compile(r"^\s*(import\b|export\s+\{|//|/\*|\*)")
FUNCTION_START = re.compile(r"^(?:export\s+)?(?:async\s+)?function\s+(\w+)", re.M)
MOTION_RENDER = re.compile(r"<(?:LazyMotion|MotionConfig|m\.)")


def recipe_sections(text: str) -> list[tuple[str, str]]:
    """(heading, text) for each `## ` section after the opt-in flag section, in file order."""
    heads = list(SECTION.finditer(text))
    sections = [(head.group(1).strip(), text[head.end():heads[i + 1].start() if i + 1 < len(heads) else len(text)])
                for i, head in enumerate(heads)]
    names = [name for name, _ in sections]
    return sections[names.index(FLAG_SECTION) + 1:] if FLAG_SECTION in names else []


def reads_flag(code: str) -> bool:
    return any(FLAG in line and not NOT_A_READ.match(line) for line in code.splitlines())


def motion_functions_without_flag(code: str) -> list[str]:
    starts = list(FUNCTION_START.finditer(code))
    ends = [m.start() for m in starts[1:]] + [len(code)]
    return [m.group(1) for m, end in zip(starts, ends)
            if MOTION_RENDER.search(code[m.start():end]) and not reads_flag(code[m.start():end])]


def opt_in_problems(text: str) -> list[str]:
    problems = []
    for name, body in recipe_sections(text):
        codes = FENCE.findall(body)
        if not any(reads_flag(code) for code in codes):
            problems.append(name)
        problems += [f"{name}: {fn}" for code in codes for fn in motion_functions_without_flag(code)]
    return problems


class RecipesReadTheOptInFlag(unittest.TestCase):
    def test_every_recipe_reads_the_flag_in_its_code(self):
        text = read_text(RECIPES_MD)
        self.assertTrue(recipe_sections(text), f"{RECIPES_MD.name} has no recipe after '## {FLAG_SECTION}'")
        self.assertEqual(opt_in_problems(text), [], f"recipes or Motion functions that never read {FLAG}")

    def test_an_import_comment_or_prose_mention_is_not_a_read(self):
        text = ("## Contents\nno code\n"
                "## Opt-in flag\n```js\nexport const EASTER_EGGS_ENABLED = true;\n```\n"
                "## Egg\n  ```js title=egg.js\n  if (!EASTER_EGGS_ENABLED) return;\n  ```\n"
                "## Import only\n```jsx\nimport { EASTER_EGGS_ENABLED } from './flag.js';\n```\n"
                "## Comment only\n```jsx\n// gated by EASTER_EGGS_ENABLED\n```\n"
                "## Prose only\nReads EASTER_EGGS_ENABLED.\n```jsx\n<LazyMotion>{children}</LazyMotion>\n```\n")
        self.assertEqual(opt_in_problems(text), ["Import only", "Comment only", "Prose only"])

    def test_each_function_that_renders_motion_reads_the_flag(self):
        text = ("## Opt-in flag\n```js\nexport const EASTER_EGGS_ENABLED = true;\n```\n"
                "## Motion\n```jsx\nexport function App({ children }) {\n  if (!EASTER_EGGS_ENABLED) return children;\n"
                "  return <LazyMotion features={f}>{children}</LazyMotion>;\n}\n\n"
                "export function RevealCard({ children }) {\n  return <m.div animate={{ opacity: 1 }}>{children}</m.div>;\n}\n"
                "function Plain() {\n  return <div />;\n}\n```\n")
        self.assertEqual(opt_in_problems(text), ["Motion: RevealCard"])


if __name__ == "__main__":
    unittest.main()
