"""Each skill states in its SKILL.md body the stack it supports, since the frontmatter carries no
compatibility key (docs/TRACEABILITY.md, maintainer decision D4).

A skill whose references hold React code states "React 18 and 19" (or "React 18/19");
fastapi-milestones states its FastAPI version and Python 3.10. A skill that ships React recipes without
the statement fails here.
"""
from __future__ import annotations

import re
import unittest

from helpers import SKILL_NAMES, SKILLS, frontmatter, read_text

REACT_STATEMENT = re.compile(r"React 18(?: and |/)19")  # "React 18 and 19" or "React 18/19"
FASTAPI_SKILL = "fastapi-milestones"
FASTAPI_STATEMENTS = ("FastAPI 0.162.5", "Python 3.10")
JSX_FENCE = "```jsx\n"


def body_of(skill: str) -> str:
    return frontmatter(read_text(SKILLS / skill / "SKILL.md"), f"{skill}/SKILL.md")[2]


def ships_react(skill: str) -> bool:
    references = SKILLS / skill / "references"
    files = sorted(references.glob("*.md")) if references.is_dir() else []
    return any(JSX_FENCE in read_text(path) for path in files)


class StackSupportStatedInTheBody(unittest.TestCase):
    def test_skills_with_react_code_state_react_18_and_19(self):
        react_skills = [skill for skill in SKILL_NAMES if ships_react(skill)]
        self.assertTrue(react_skills, "no skill ships React code")
        missing = [skill for skill in react_skills if not REACT_STATEMENT.search(body_of(skill))]
        self.assertEqual(missing, [], "skills with React code whose body does not say React 18 and 19")

    def test_fastapi_milestones_states_fastapi_and_python(self):
        body = body_of(FASTAPI_SKILL)
        self.assertEqual([s for s in FASTAPI_STATEMENTS if s not in body], [], f"{FASTAPI_SKILL}/SKILL.md body lacks")


if __name__ == "__main__":
    unittest.main()
