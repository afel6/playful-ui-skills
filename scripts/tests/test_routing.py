"""Word-overlap routing checks for the four skill descriptions.

These tests match description words: a small router scores each prompt in
fixtures/routing-prompts.json against the `description:` line of every skill.
They run no model and are not a live trigger check; a model that reads the
same descriptions may route a prompt differently.

Router rules:
- Tokens: the text is lowercased, each run of [a-z0-9]+ is one token, tokens
  in STOP_WORDS are dropped and each token counts once. There is no stemming:
  "form" and "forms" are different tokens, "opted-in" is the two tokens
  "opted" and "in", and letters outside a-z split a word.
- Score: the number of distinct prompt tokens that also occur in a
  description.
- Route: the skill with the highest score when that score is at least
  MIN_SCORE and no other skill has the same score; otherwise NO_ROUTE.

Each description is read from the frontmatter `description:` line of
skills/<name>/SKILL.md and must equal the `description:` line of
skills/<name>/skill.yaml (one pair of matching quotes is dropped from each).
Positive prompts must route to their skill. A negative prompt comes from a
zone where play is forbidden and may take only the routes that
ALLOWED_NEGATIVE_ROUTES lists for its category.
"""

import re
import tempfile
import unittest
from pathlib import Path

from helpers import SKILL_NAMES, SKILLS, frontmatter, key_values, read_json, read_text, rel

# unittest leaves this module's frames out of its failure reports, so a failed
# check shows only its message; every message names what it checked.
__unittest = True

PROMPTS_PATH = Path(__file__).resolve().parent / "fixtures" / "routing-prompts.json"

NO_ROUTE = "none"
MIN_SCORE = 3
MIN_POSITIVES_PER_SKILL = 5
MIN_NEGATIVES_PER_CATEGORY = 3

ALLOWED_NEGATIVE_ROUTES = {
    "auth": frozenset({NO_ROUTE}),
    "payments": frozenset({NO_ROUTE}),
    "forms": frozenset({NO_ROUTE, "professional-microinteractions", "fastapi-milestones"}),
    "errors": frozenset({NO_ROUTE, "professional-microinteractions", "fastapi-milestones"}),
    "dense-data": frozenset({NO_ROUTE, "fastapi-milestones"}),
    "not-opted-in": frozenset({NO_ROUTE, "fastapi-milestones"}),
}

TOKEN_RE = re.compile(r"[a-z0-9]+")

# English function words, contraction fragments and the verbs of a request.
STOP_WORDS = frozenset("""
    a about after again all also am an and any are aren as at be been before
    being both but by can could d did didn do does doesn doing don done down
    during each either even ever every few for from further had has have
    having he her here hers him his how i if in into is isn it its itself just
    ll m me might more most must my no nor not now of off on once only or
    other our ours out over own re s same shall she should so some such t than
    that the their theirs them then there these they this those through to too
    under until up us ve very was wasn we were what when where which while who
    whom why will with won would you your yours
    add build create get give help implement let lets like make need please
    put set show use using want
""".split())


def tokenize(text):
    """The distinct non-stop tokens of text."""
    return frozenset(TOKEN_RE.findall(text.lower())) - STOP_WORDS


def scores(prompt, descriptions):
    """{skill: number of distinct prompt tokens found in its description}."""
    prompt_tokens = tokenize(prompt)
    return {name: len(prompt_tokens & tokenize(text)) for name, text in descriptions.items()}


def route(prompt, descriptions):
    """The single top-scoring skill at or above MIN_SCORE, else NO_ROUTE."""
    by_skill = scores(prompt, descriptions)
    if not by_skill:
        return NO_ROUTE
    best = max(by_skill.values())
    leaders = [name for name, value in by_skill.items() if value == best]
    if best < MIN_SCORE or len(leaders) != 1:
        return NO_ROUTE
    return leaders[0]


def skill_description(skill_dir):
    """The description SKILL.md and skill.yaml share; AssertionError with one line otherwise."""
    md_path, yaml_path = skill_dir / "SKILL.md", skill_dir / "skill.yaml"
    _, front, _ = frontmatter(read_text(md_path), rel(md_path))
    description = front.get("description", "")
    if not description:
        raise AssertionError(f"{rel(md_path)} frontmatter has no description")
    _, values = key_values(read_text(yaml_path).splitlines(), rel(yaml_path))
    if values.get("description") != description:
        raise AssertionError(f"{rel(yaml_path)} description differs from {rel(md_path)}")
    return description


def load_descriptions(skills_root=SKILLS):
    """({skill: description}, [one line per skill whose description cannot be read])."""
    descriptions, problems = {}, []
    for name in SKILL_NAMES:
        try:
            descriptions[name] = skill_description(skills_root / name)
        except AssertionError as problem:
            problems.append(str(problem))
    return descriptions, problems


def load_prompts(path=PROMPTS_PATH):
    return read_json(path)


def describe_miss(entry, wanted, routed, descriptions):
    by_skill = scores(entry["prompt"], descriptions)
    detail = ", ".join("%s=%d" % (name, by_skill[name]) for name in sorted(by_skill))
    return "%s: %s, routed to %s (scores %s): %s" % (entry["id"], wanted, routed, detail, entry["prompt"])


def positive_misroutes(entries, descriptions):
    """One line per positive prompt that does not route to its skill."""
    misses = []
    for entry in entries:
        routed = route(entry["prompt"], descriptions)
        if routed != entry["skill"]:
            misses.append(describe_miss(entry, "expected " + entry["skill"], routed, descriptions))
    return misses


def negative_misroutes(entries, descriptions):
    """One line per negative prompt that takes a route its category does not allow."""
    misses = []
    for entry in entries:
        allowed = ALLOWED_NEGATIVE_ROUTES[entry["category"]]
        routed = route(entry["prompt"], descriptions)
        if routed not in allowed:
            wanted = "%s allows %s" % (entry["category"], "/".join(sorted(allowed)))
            misses.append(describe_miss(entry, wanted, routed, descriptions))
    return misses


class RoutingPromptsTest(unittest.TestCase):
    """The prompt list itself: unique ids, known labels, enough cases."""

    def setUp(self):
        self.prompts = load_prompts()

    def test_ids_are_unique(self):
        ids = [entry["id"] for group in self.prompts.values() for entry in group]
        duplicates = sorted({entry_id for entry_id in ids if ids.count(entry_id) > 1})
        self.assertEqual(duplicates, [], "duplicate prompt ids")

    def test_every_entry_has_a_prompt_and_a_known_label(self):
        bad = [entry.get("id") for entry in self.prompts["positives"]
               if entry.get("skill") not in SKILL_NAMES or not str(entry.get("prompt", "")).strip()]
        bad += [entry.get("id") for entry in self.prompts["negatives"]
                if entry.get("category") not in ALLOWED_NEGATIVE_ROUTES
                or not str(entry.get("prompt", "")).strip()]
        self.assertEqual(bad, [], "entries with an unknown skill or category, or no prompt")

    def test_each_skill_has_enough_positive_prompts(self):
        counts = {name: 0 for name in SKILL_NAMES}
        for entry in self.prompts["positives"]:
            counts[entry["skill"]] += 1
        short = {name: n for name, n in counts.items() if n < MIN_POSITIVES_PER_SKILL}
        self.assertEqual(short, {}, "skills with fewer than %d positive prompts" % MIN_POSITIVES_PER_SKILL)

    def test_each_category_has_enough_negative_prompts(self):
        counts = {category: 0 for category in ALLOWED_NEGATIVE_ROUTES}
        for entry in self.prompts["negatives"]:
            counts[entry["category"]] += 1
        short = {name: n for name, n in counts.items() if n < MIN_NEGATIVES_PER_CATEGORY}
        self.assertEqual(short, {}, "categories with fewer than %d negative prompts" % MIN_NEGATIVES_PER_CATEGORY)


class DescriptionRoutingTest(unittest.TestCase):
    """The real descriptions under skills/ against the prompt list."""

    def descriptions(self):
        descriptions, problems = load_descriptions()
        if problems:
            self.fail("cannot route without every skill description: " + "; ".join(problems))
        return descriptions

    def test_every_skill_has_the_same_description_in_both_files(self):
        self.assertEqual(sorted(self.descriptions()), sorted(SKILL_NAMES))

    def test_positive_prompts_route_to_their_skill(self):
        entries = load_prompts()["positives"]
        misses = positive_misroutes(entries, self.descriptions())
        if misses:
            self.fail("%d of %d positive prompts misrouted:\n%s" % (len(misses), len(entries), "\n".join(misses)))

    def test_negative_prompts_take_only_allowed_routes(self):
        entries = load_prompts()["negatives"]
        misses = negative_misroutes(entries, self.descriptions())
        if misses:
            self.fail("%d of %d negative prompts misrouted:\n%s" % (len(misses), len(entries), "\n".join(misses)))


def words(count, prefix="w"):
    """count distinct content words that are not stop words, as one string."""
    return " ".join("%s%d" % (prefix, number) for number in range(count))


class RouterRulesTest(unittest.TestCase):
    """The tokenizer, the scores and the route rule on synthetic text."""

    def test_text_is_lowercased_before_matching(self):
        """Catches a regex run on the original text, or IGNORECASE without lower()."""
        self.assertEqual(tokenize("Konami CODE"), frozenset({"konami", "code"}))

    def test_uppercase_prompt_routes_to_lowercase_description(self):
        """Catches a case-sensitive comparison of tokens."""
        self.assertEqual(route(words(MIN_SCORE).upper(), {"x": words(MIN_SCORE)}), "x")

    def test_characters_outside_a_to_z_and_digits_split_tokens(self):
        """Catches \\w+ tokens, which keep underscores and accented letters."""
        self.assertEqual(
            tokenize("milestone_unlocked opted-in über 7-day"),
            frozenset({"milestone", "unlocked", "opted", "ber", "7", "day"}))

    def test_stop_words_are_lowercase_letters_only(self):
        """Catches a stop word that the lowercased [a-z0-9]+ tokens can never equal."""
        bad = sorted(word for word in STOP_WORDS if not re.fullmatch("[a-z]+", word))
        self.assertEqual(bad, [])

    def test_shared_stop_words_score_nothing(self):
        """Catches a missing stop-word filter."""
        text = "the and with for our"
        self.assertEqual(scores(text, {"x": text}), {"x": 0})

    def test_stop_words_do_not_lift_a_score_to_the_minimum(self):
        """Catches a stop-word filter missing on one side or in route."""
        text = words(MIN_SCORE - 1) + " the and with for our"
        self.assertEqual(scores(text, {"x": text}), {"x": MIN_SCORE - 1})
        self.assertEqual(route(text, {"x": text}), NO_ROUTE)

    def test_only_whole_tokens_match(self):
        """Catches a substring match."""
        self.assertEqual(scores("form", {"x": "platform forms formal reform"}), {"x": 0})

    def test_repeated_prompt_word_counts_once(self):
        """Catches counting occurrences in the prompt."""
        self.assertEqual(scores("confetti confetti confetti", {"x": "confetti"}), {"x": 1})

    def test_repeated_description_word_counts_once(self):
        """Catches counting occurrences in the description."""
        self.assertEqual(scores("confetti", {"x": "confetti confetti"}), {"x": 1})

    def test_exactly_the_minimum_routes(self):
        """Catches > instead of >= against MIN_SCORE."""
        self.assertEqual(route(words(MIN_SCORE), {"x": words(MIN_SCORE)}), "x")

    def test_one_below_the_minimum_does_not_route(self):
        """Catches a minimum lower than MIN_SCORE."""
        self.assertEqual(route(words(MIN_SCORE), {"x": words(MIN_SCORE - 1)}), NO_ROUTE)

    def test_tie_at_the_top_gives_no_route_in_either_order(self):
        """Catches max() keeping the first, or the last one winning."""
        both = {"a": words(MIN_SCORE), "b": words(MIN_SCORE)}
        self.assertEqual(route(words(MIN_SCORE), both), NO_ROUTE)
        self.assertEqual(route(words(MIN_SCORE), dict(reversed(list(both.items())))), NO_ROUTE)

    def test_tie_below_the_top_does_not_block(self):
        """Catches a rule that wants every score distinct."""
        full = words(MIN_SCORE + 1)
        parts = full.split()
        descriptions = {"a": full, "b": " ".join(parts[:MIN_SCORE]), "c": " ".join(parts[1:])}
        self.assertEqual(scores(full, descriptions),
                         {"a": MIN_SCORE + 1, "b": MIN_SCORE, "c": MIN_SCORE})
        self.assertEqual(route(full, descriptions), "a")

    def test_highest_score_wins_over_the_first_at_the_minimum(self):
        """Catches returning the first skill that reaches the minimum."""
        full = words(MIN_SCORE + 1)
        descriptions = {"first": " ".join(full.split()[:MIN_SCORE]), "second": full}
        self.assertEqual(route(full, descriptions), "second")

    def test_empty_inputs_give_no_route(self):
        """Catches a crash or a route on an empty prompt, a stop-word prompt or no skills."""
        descriptions = {"x": words(MIN_SCORE)}
        self.assertEqual(route("", descriptions), NO_ROUTE)
        self.assertEqual(route("the and with for our", descriptions), NO_ROUTE)
        self.assertEqual(route(words(MIN_SCORE), {}), NO_ROUTE)


class MisrouteListsTest(unittest.TestCase):
    """The misroute lists, on descriptions built so each prompt's route is known."""

    PLAY, PRO, EGG, FAST = "playful-ui", "professional-microinteractions", "website-easter-eggs", "fastapi-milestones"
    PREFIX = {PLAY: "u", PRO: "p", EGG: "e", FAST: "f"}
    UNMATCHED = "nothing shared here"

    def setUp(self):
        self.descriptions = {name: words(MIN_SCORE, mark) for name, mark in self.PREFIX.items()}

    def prompt_for(self, skill):
        return words(MIN_SCORE, self.PREFIX[skill]) if skill in self.PREFIX else self.UNMATCHED

    def negative(self, entry_id, category, skill):
        return {"id": entry_id, "category": category, "prompt": self.prompt_for(skill)}

    def test_negative_misroutes_lists_exactly_the_disallowed_routes(self):
        """Catches allowing every route except playful-ui and website-easter-eggs."""
        entries = [
            self.negative("forms-pro", "forms", self.PRO),
            self.negative("errors-pro", "errors", self.PRO),
            self.negative("auth-pro", "auth", self.PRO),
            self.negative("dense-pro", "dense-data", self.PRO),
            self.negative("pay-fast", "payments", self.FAST),
            self.negative("opt-fast", "not-opted-in", self.FAST),
            self.negative("auth-play", "auth", self.PLAY),
            self.negative("forms-egg", "forms", self.EGG),
            self.negative("auth-none", "auth", NO_ROUTE),
        ]
        reported = [line.split(":")[0] for line in negative_misroutes(entries, self.descriptions)]
        self.assertEqual(reported, ["auth-pro", "dense-pro", "pay-fast", "auth-play", "forms-egg"])

    def line(self, entry_id, wanted, routed, scored, prompt):
        detail = ", ".join("%s=%d" % (name, scored.get(name, 0)) for name in sorted(self.PREFIX))
        return "%s: expected %s, routed to %s (scores %s): %s" % (entry_id, wanted, routed, detail, prompt)

    def test_positive_misroutes_reports_no_route_and_other_skills(self):
        """Catches a positive list that skips NO_ROUTE or flags a correct route."""
        entries = [
            {"id": "ok", "skill": self.FAST, "prompt": self.prompt_for(self.FAST)},
            {"id": "other", "skill": self.FAST, "prompt": self.prompt_for(self.PLAY)},
            {"id": "none", "skill": self.PRO, "prompt": self.UNMATCHED},
        ]
        expected = [
            self.line("other", self.FAST, self.PLAY, {self.PLAY: MIN_SCORE}, entries[1]["prompt"]),
            self.line("none", self.PRO, NO_ROUTE, {}, self.UNMATCHED),
        ]
        self.assertEqual(positive_misroutes(entries, self.descriptions), expected)


class DescriptionReaderTest(unittest.TestCase):
    """load_descriptions on a temporary skills folder."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def text_for(self, name):
        return "Plain text for " + name

    def write(self, name, md_text=None, yaml_description=None):
        """Write SKILL.md and skill.yaml with LF line ends; None keeps the default text."""
        folder = self.root / name
        folder.mkdir(exist_ok=True)
        text = self.text_for(name)
        if md_text is None:
            md_text = "---\nname: %s\ndescription: %s\n---\nBody\n" % (name, text)
        if yaml_description is None:
            yaml_description = text
        (folder / "SKILL.md").write_bytes(md_text.encode("utf-8"))
        (folder / "skill.yaml").write_bytes(('description: "%s"\n' % yaml_description).encode("utf-8"))

    def write_all(self):
        for name in SKILL_NAMES:
            self.write(name)

    def md(self, name):
        return str(self.root / name / "SKILL.md")

    def yaml(self, name):
        return str(self.root / name / "skill.yaml")

    def test_matching_files_give_the_descriptions(self):
        """Catches a reader that keeps quotes or reports a false problem."""
        self.write_all()
        self.assertEqual(load_descriptions(self.root),
                         ({name: self.text_for(name) for name in SKILL_NAMES}, []))

    def test_yaml_that_differs_by_a_space_or_case_is_reported(self):
        """Catches stripping, case-folding or a substring comparison."""
        self.write_all()
        self.write("playful-ui", yaml_description=self.text_for("playful-ui") + " ")
        self.write("fastapi-milestones", yaml_description=self.text_for("fastapi-milestones").lower())
        descriptions, problems = load_descriptions(self.root)
        self.assertEqual(sorted(descriptions), ["professional-microinteractions", "website-easter-eggs"])
        self.assertEqual(problems, [
            "%s description differs from %s" % (self.yaml("playful-ui"), self.md("playful-ui")),
            "%s description differs from %s" % (self.yaml("fastapi-milestones"), self.md("fastapi-milestones"))])

    def test_description_after_the_frontmatter_is_not_read(self):
        """Catches a search of the whole file for a description line."""
        self.write_all()
        self.write("website-easter-eggs", md_text="---\nname: x\n---\ndescription: Body only\n")
        descriptions, problems = load_descriptions(self.root)
        self.assertNotIn("website-easter-eggs", descriptions)
        self.assertEqual(problems, ["%s frontmatter has no description" % self.md("website-easter-eggs")])

    def test_missing_skill_files_are_reported_in_order(self):
        """Catches an exception or a skipped skill when files are missing."""
        self.assertEqual(load_descriptions(self.root), ({}, [
            "%s is missing" % self.md(name) for name in SKILL_NAMES]))

    def test_one_missing_yaml_is_reported_for_that_skill_only(self):
        """Catches a missing yaml that is ignored or spreads to other skills."""
        self.write_all()
        (self.root / "playful-ui" / "skill.yaml").unlink()
        descriptions, problems = load_descriptions(self.root)
        self.assertEqual(sorted(descriptions), sorted(SKILL_NAMES[1:]))
        self.assertEqual(problems, ["%s is missing" % self.yaml("playful-ui")])


if __name__ == "__main__":
    unittest.main()
