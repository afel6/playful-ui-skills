"""Content rules for the playful-ui, professional-microinteractions and website-easter-eggs skills.

Each rule is a function (text, where) -> list of one-line problems; `where` is the repo-relative path of the file.
RealFiles runs the rules on the skill files, RuleFixtures proves every rule on a bad and a good inline fixture.
"""
import re
import unittest
from itertools import zip_longest

from helpers import SKILL_NAMES, SKILLS, frontmatter, list_dir, read_text, rel

SCOPE = ("playful-ui", "professional-microinteractions", "website-easter-eggs")
GUARDS = SKILLS / "playful-ui" / "references" / "guards.mjs"
MAIN_REL = "skills/playful-ui/SKILL.md"
CODE_LANGS = ("css", "js", "jsx", "html", "json")
LAYOUT = "width|height|top|left|right|bottom|margin|padding"
TRANSITION_ALL = r"transition[-a-z]*\s*:\s*[^;{}]*\ball\b"
TRANSITION_LAYOUT = r"transition(?:-property)?\s*:[^;{}]*\b(?:" + LAYOUT + r")\b"
LAYOUT_DECL = r"(?<![\w-])(?:" + LAYOUT + r")[\w-]*\s*:"
MOTION_PROP = r"\b(?:animate|initial|exit|whileHover|whileTap|whileInView)=\{\{(.*?)\}\}"
HEADING = re.compile(r"^#{1,6}\s+(.*)$")
ITEM = re.compile(r"^(\d+)\.\s+(.*)$")
STEP_NAMES = (("view transition", 2), ("auto-animate", 3), ("confetti", 5), ("lottie", 6), ("motion", 4), ("css", 1))
ARROW_KEYS = ((1, r"\bCSS\b"), (2, r"(?i:view transition)"), (3, r"(?i:auto-animate)"),
              (4, r"\bMotion\b"), (5, r"(?i:confetti)"), (6, r"(?i:lottie)"))
PATTERNS = ("Hover and press feedback", "Magnetic buttons", "Cursor effects", "Confetti and celebrations",
            "Skeleton and loading play", "Empty-state play", "Keyboard easter eggs", "Logo-click and hover secrets",
            "Console greetings", "Sound toggles", "Seasonal touches",
            "Scroll-driven reveals", "Toasts and notifications", "Haptics", "Page transitions",
            "Drag and swipe gestures")
LABELS = ("Owner", "What it is", "When to use", "When not to use", "Sketch", "Accessibility", "Performance",
          "Reduced motion")
NEGATIONS = re.compile(r"\b(?:not|never|no|avoid|don['’]t|dont|without|except|forbidden|unless)\b", re.I)


def X(regex):
    """A case-insensitive regex row; a plain string row is matched literally."""
    return re.compile(regex, re.I)


REQUIRED = {
    "skills/playful-ui/SKILL.md": [
        ("BR-15", "professional by default"), ("BR-15", "opt-in"), ("SL-02", "thin layer"),
        ("SL-17", "zero-bundle"), ("SL-21", "@lottiefiles/dotlottie-web"), ("SL-21", "lottie_light"),
        ("SL-21", X(r"\beval\b")), ("SL-24", "@formkit/auto-animate"), ("SL-26", "404"), ("SL-27", "earned"),
        ("SL-28", "under 2 s"), ("SL-28", "skippable"), ("SL-30", "dense data tables"), ("SL-32", "destructive"),
        ("SL-33", "ambient"), ("SL-37", "one hero motion"), ("SL-37", X(r"(two or three|2[-–]3) supporting")),
        ("SL-48", "/delight"), ("SL-48", "/animate"), ("SL-48", "/onboard"), ("SL-48", "/audit"),
        ("SL-49", "frontend-design"), ("SL-49", "emil:"), ("SL-51", "web-design-guidelines"),
        ("SL-64", "## Zones"), ("SL-64", "## Library decision tree"), ("SL-64", "## Verification checklist"),
        ("SL-62", "React 18"), ("SL-62", "FastAPI"), ("SL-72", "zone and trust"),
        ("SL-73", X(r"reduced[- ]motion check")), ("SL-74", "flash and autoplay"),
        ("SL-75", "performance and bundle"), ("SL-76", X(r"keyboard and screen[- ]reader")),
        ("SL-77", "audit and visual"), ("SL-77", "desktop"), ("SL-77", "mobile"),
        ("hand-off", "playful-ui-skills:professional-microinteractions"),
        ("hand-off", "playful-ui-skills:website-easter-eggs"), ("hand-off", "playful-ui-skills:fastapi-milestones"),
        ("hand-off", "section-team:alive-web"), ("hand-off", "impeccable"),
        ("hand-off", "references/patterns.md"), ("hand-off", "references/guards.mjs"),
        ("hand-off", "references/guards.md"),
    ],
    "skills/professional-microinteractions/SKILL.md": [
        ("SL-04", X(r"100[-–]200 ?ms")), ("SL-04", X(r"500 ?ms")), ("SL-25", "screen-entry"),
        ("SL-29", "transform"), ("SL-29", "opacity"), ("SL-31", X(r"300 ?ms")), ("SL-31", "recovery"),
        ("BR-28", "no celebration"), ("BR-28", "no jokes"), ("SL-34", "transition: all"), ("misc", "aria-live"),
        ("hand-off", "playful-ui-skills:playful-ui"), ("hand-off", "references/snippets.md"),
    ],
    "skills/website-easter-eggs/SKILL.md": [
        ("BR-27", "opt-in flag"), ("SL-11", "dashboards"), ("SL-12", "single click"), ("SL-12", "home"),
        ("SL-13", "console"), ("SL-13", "stack"), ("SL-13", "error log"), ("SL-15", "start date"),
        ("SL-15", "end date"), ("SL-15", "remove"), ("SL-18", 'reducedMotion="user"'), ("SL-19", "LazyMotion"),
        ("SL-19", "`m`"), ("SL-50", "motion-ai"), ("SL-10", X(r"2\.3\.1")), ("misc", "createKonamiListener"),
        ("hand-off", "playful-ui-skills:playful-ui"), ("hand-off", "references/recipes.md"),
    ],
    "skills/playful-ui/references/patterns.md": [
        ("SL-35", "INP"), ("SL-35", X(r"16\.7 ?ms")), ("SL-39", X(r"2\.3\.1")), ("SL-38", X(r"2\.2\.2")),
        ("SL-40", X(r"2\.3\.3")), ("SL-36", X(r"import\(")), ("SL-14", "muted by default"),
        ("SL-43", "modal close"), ("SL-34", "transform and opacity"), ("SL-41", "prefers-reduced-motion"),
        ("SL-42", "aria"), ("SL-05", "hero"), ("SL-06", "native pointer"), ("SL-08", "5 s"), ("SL-09", "filters"),
    ],
}


def required_problems(text, where, rows):
    """One line per (row id, pattern) that the text lacks."""
    problems = []
    for row_id, pattern in rows:
        rx = pattern if isinstance(pattern, re.Pattern) else X(re.escape(pattern))
        if not rx.search(text):
            problems.append(f"{where}: missing {row_id}: {rx.pattern}")
    return problems


# Decision trees

def step_of(name):
    low = name.lower()
    return next((step for key, step in STEP_NAMES if key in low), None)


def tree_items(lines, index):
    """[line number, text] of the numbered items after the heading at lines[index]."""
    items, blank = [], False
    for number, line in enumerate(lines[index + 1:], index + 2):
        if ITEM.match(line):
            items.append([number, line])
            blank = False
        elif HEADING.match(line):
            break
        elif not line.strip():
            blank = True
        elif items and blank and line[0] not in " \t":
            break
        elif items:
            items[-1][1] += "\n" + line
            blank = False
    return items


def list_problems(where, head_line, items, main):
    if not items:
        return [f"{where}:{head_line}: no numbered list after the decision tree heading"]
    problems, steps = [], []
    for position, (number, text) in enumerate(items, 1):
        first = text.split("\n", 1)[0]
        bold = re.match(r"\d+\.\s+\*\*(.+?)\*\*", first)
        if int(ITEM.match(first).group(1)) != position:
            problems.append(f"{where}:{number}: item is numbered out of order (expected {position})")
        step = step_of(bold.group(1)) if bold else None
        if step is None:
            problems.append(f"{where}:{number}: item has no known bold step name")
            continue
        steps.append(step)
        if main and step >= 2 and "Step up when" not in text:
            problems.append(f"{where}:{number}: step {step} lacks 'Step up when'")
    if steps != [1, 2, 3, 4, 5, 6]:
        problems.append(f"{where}:{head_line}: decision tree steps are {steps}, expected 1-6 in order")
    return problems


def arrow_problems(lines, where):
    problems = []
    for number, line in enumerate(lines, 1):
        if "→" not in line and "->" not in line:
            continue
        found = [(m.start(), step) for step, rx in ARROW_KEYS if (m := re.search(rx, line))]
        order = [step for _, step in sorted(found)]
        if len(found) >= 3 and order != sorted(order):
            problems.append(f"{where}:{number}: arrow line names the libraries in steps {order}, not in order")
    return problems


def tree_problems(text, where):
    main = where == MAIN_REL
    lines, problems, found = text.split("\n"), [], False
    for index, line in enumerate(lines):
        head = HEADING.match(line)
        if head and "decision tree" in head.group(1).lower():
            found = True
            problems += list_problems(where, index + 1, tree_items(lines, index), main)
    if main and not found:
        problems.append(f"{where}: no heading containing 'decision tree'")
    return problems + arrow_problems(lines, where)


# Patterns

def bullet(label, lines):
    """The text of the `- **label:**` bullet: the rest of its line and the lines up to the next bullet."""
    for i, line in enumerate(lines):
        m = re.match(rf"- \*\*{re.escape(label)}:\*\*(.*)$", line)
        if m:
            text = [m.group(1)]
            for nxt in lines[i + 1:]:
                if nxt.startswith("- **"):
                    break
                text.append(nxt)
            return "\n".join(text).strip()
    return ""


def pattern_sections(lines):
    """[(line number, N, name, section lines)] of every '### N. Name' heading."""
    heads = [(i, m) for i, line in enumerate(lines) if (m := re.match(r"###\s+(\d+)\.\s+(.*?)\s*$", line))]
    sections = []
    for i, m in heads:
        end = next((j for j in range(i + 1, len(lines)) if re.match(r"#{2,3}\s", lines[j])), len(lines))
        sections.append((i + 1, int(m.group(1)), m.group(2), lines[i + 1:end]))
    return sections


def section_problems(where, line, number, body):
    problems = []
    for label in LABELS:
        text = bullet(label, body)
        if not text:
            problems.append(f"{where}:{line}: pattern {number} lacks a '- **{label}:**' bullet with text")
        elif label == "Accessibility" and not re.search(r"(?i)text|aria|announce", text):
            problems.append(f"{where}:{line}: pattern {number} Accessibility names no visible text, ARIA or announcement")
        elif label == "Owner":
            ids = set(re.findall(r"playful-ui-skills:([A-Za-z0-9_-]+)", text))
            if len(ids) != 1 or not ids <= set(SCOPE):
                problems.append(f"{where}:{line}: pattern {number} Owner must name exactly one of the three skills")
    return problems


def pattern_problems(text, where):
    sections = pattern_sections(text.split("\n"))
    problems = []
    for i, (want, got) in enumerate(zip_longest(enumerate(PATTERNS, 1), sections), 1):
        if got is None or want is None or (got[1], got[2]) != want:
            found = "nothing" if got is None else f"'### {got[1]}. {got[2]}'"
            expect = "no heading" if want is None else f"'### {want[0]}. {want[1]}'"
            problems.append(f"{where}:{got[0] if got else 1}: heading {i} is {found}, expected {expect}")
    for line, number, _name, body in sections:
        problems += section_problems(where, line, number, body)
    return problems


# Fenced code

def fenced_blocks(text):
    """(first body line number, language, body) of every fenced block; one left open runs to the end."""
    blocks, lang, start, body = [], None, 0, []
    for number, line in enumerate(text.split("\n"), 1):
        if lang is None:
            opening = re.match(r"\s*```\s*([\w+-]*)", line)
            if opening:
                lang, start, body = opening.group(1).lower(), number + 1, []
        elif re.match(r"\s*```\s*$", line):
            blocks.append((start, lang, "\n".join(body)))
            lang = None
        else:
            body.append(line)
    if lang is not None:
        blocks.append((start, lang, "\n".join(body)))
    return blocks


def line_of(body, index):
    return body.count("\n", 0, index)


def hits(body, pattern, message, flags=0):
    return [(line_of(body, m.start()), message) for m in re.finditer(pattern, body, flags)]


def needs(body, pattern, message):
    return [] if re.search(pattern, body) else [(0, message)]


def keyframe_body(body, start):
    depth, i = 1, start
    while i < len(body) and depth:
        depth += (body[i] == "{") - (body[i] == "}")
        i += 1
    return body[start:i]


def style_problems(body):
    found = hits(body, TRANSITION_ALL, "transition on all properties")
    found += hits(body, TRANSITION_LAYOUT, "transition on a layout property")
    for m in re.finditer(r"@keyframes[^{]*\{", body):
        chunk = keyframe_body(body, m.end())
        found += [(line_of(body, m.end() + k.start()), "layout property inside @keyframes")
                  for k in re.finditer(LAYOUT_DECL, chunk)]
    for m in re.finditer(MOTION_PROP, body, re.S):
        found += [(line_of(body, m.start(1) + k.start()), "layout property in a Motion prop")
                  for k in re.finditer(LAYOUT_DECL, m.group(1))]
    return found


# A LazyMotion feature bundle module: one import of domAnimation or domMax and its default export, nothing else.
MOTION_FEATURES_ONLY = re.compile(
    r"""(?:\s*//[^\n]*)*\s*import\s*\{\s*(domAnimation|domMax)\s*\}\s*from\s*["']motion/react["'];?\s*"""
    r"""export\s+default\s+\1;?\s*""")


def motion_problems(body, allowed):
    if not re.search(r"""from\s+["']motion/react["']|<motion\.|motion\.div""", body):
        return []
    found = [] if allowed else [(0, "Motion snippet outside skills/website-easter-eggs/")]
    if MOTION_FEATURES_ONLY.fullmatch(body):  # no components here: the LazyMotion rules apply to its importer
        return found
    found += needs(body, r"LazyMotion", "Motion snippet lacks LazyMotion")
    found += needs(body, r"<m\.", "Motion snippet lacks <m. elements")
    found += needs(body, r"""MotionConfig\s+reducedMotion=["']user["']""", 'Motion snippet lacks MotionConfig reducedMotion="user"')
    return found + hits(body, r"<motion\.", "<motion. element instead of <m.")


def confetti_problems(body):
    if not re.search(r"canvas-confetti|confetti\(", body):
        return []
    found = needs(body, r"disableForReducedMotion:\s*true", "confetti snippet lacks disableForReducedMotion: true")
    found += needs(body, r"""import\(\s*["']canvas-confetti["']\s*\)""", 'confetti snippet lacks import("canvas-confetti")')
    return found + hits(body, r"""from\s+["']canvas-confetti["']""", "static import of canvas-confetti")


def lottie_problems(body):
    found = hits(body, r"""from\s+["']lottie-web["']|import\(\s*["']lottie-web["']\s*\)""", "imports bare lottie-web")
    if "@lottiefiles/dotlottie" in body:
        found += needs(body, r"""import\(\s*["']@lottiefiles/dotlottie-web["']\s*\)""", "dotLottie is not loaded with a dynamic import")
        found += needs(body, r"setWasmUrl", "dotLottie snippet lacks setWasmUrl")
    return found


CANVAS_BRANCH = r"""(?:\?|:|&&)\s*\(?\s*(<canvas\b[^>]*\bref=)"""
LIVE_BRANCH = r"""(?:&&|\?|:)\s*\(?\s*(?:<>\s*)?<\w+[^>]*(?:role=["']status["']|aria-live=)"""
FAILURE_COPY = re.compile(r"""(?P<q>["'`])(?:(?!(?P=q))[^\n])*?\b(?:failed|not saved|try again)\b(?:(?!(?P=q))[^\n])*(?P=q)""", re.I)
STATUS_ELEMENT = re.compile(r"""<(\w+)\b[^>]*role=["']status["'][^>]*>""")
BARE_STATE = re.compile(r"\s*\{(\w+)\}\s*")
STATUS_TEXT = r"""role=["']status["'][^>]*>\s*\{(\w+)\}"""
STATUS_CLEAR_MS = 2000
MIN_CLEARS = 2


def canvas_ref_problems(body):
    return [(line_of(body, m.start(1)), "canvas a ref feeds is rendered conditionally")
            for m in re.finditer(CANVAS_BRANCH, body)]


def live_region_problems(body):
    return hits(body, LIVE_BRANCH, "live region mounted only when it has text")


def clear_delay(body, setter):
    """Delay in ms of `setTimeout(() => setter(""), X)`, None when there is no such call."""
    m = re.search(rf"""setTimeout\(\s*\(\)\s*=>\s*{setter}\(\s*(?:""|'')\s*\)\s*,\s*(\w+)\s*\)""", body)
    if not m:
        return None
    named = re.search(rf"const\s+{m.group(1)}\s*=\s*(\d+)\s*;", body)
    value = m.group(1) if m.group(1).isdigit() else named and named.group(1)
    return int(value) if value else None


def status_clear_problems(body):
    found = []
    for m in re.finditer(STATUS_TEXT, body):
        state = re.search(rf"const\s*\[\s*{m.group(1)}\s*,\s*(\w+)\s*\]\s*=\s*useState\(", body)
        if not state:
            continue
        at, delay = line_of(body, m.start()), clear_delay(body, state.group(1))
        if delay is None:
            found.append((at, "status text never clears"))
        elif delay != STATUS_CLEAR_MS:
            found.append((at, f"status clears after {delay} ms, not {STATUS_CLEAR_MS}"))
        if not re.search(r"useEffect\(\s*\(\)\s*=>\s*\(\)\s*=>\s*clearTimeout\(", body):
            found.append((at, "status timer not cleared on unmount"))
        if body.count("clearTimeout(") < MIN_CLEARS:
            found.append((at, "status timer not cleared before a new status"))
    return found


def failure_constants(body):
    return {m.group(1) for m in re.finditer(rf"const\s+(\w+)\s*=\s*{FAILURE_COPY.pattern}\s*;", body, FAILURE_COPY.flags)}


def failure_setter_calls(body, content, names):
    """Lines of `setX(...)` calls whose argument is failure copy, for the state `{x}` that `content` shows."""
    bare = BARE_STATE.fullmatch(content)
    state = bare and re.search(rf"const\s*\[\s*{bare.group(1)}\s*,\s*(\w+)\s*\]\s*=\s*useState\(", body)
    if not state:
        return []
    return [line_of(body, m.start()) for m in re.finditer(rf"\b{state.group(1)}\(([^)\n]*)\)", body)
            if FAILURE_COPY.search(m.group(1)) or names & set(re.findall(r"\w+", m.group(1)))]


def failure_status_problems(body):
    status = list(STATUS_ELEMENT.finditer(body))
    failure = FAILURE_COPY.search(body)
    if not status or not failure:
        return []
    found, names = [], failure_constants(body)
    for m in status:
        close = body.find(f"</{m.group(1)}>", m.end())
        content = body[m.end():close if close >= 0 else len(body)]
        at = line_of(body, m.start())
        if FAILURE_COPY.search(content):
            found.append((at, "failure text in a status region"))
        found += [(n, "failure text in a status region") for n in failure_setter_calls(body, content, names)]
    if not re.search(r"""role=["']alert["']|aria-describedby=""", body):
        found.append((line_of(body, failure.start()), "failure text without an alert region"))
    return found


def code_problems(text, where):
    allowed = where.startswith("skills/website-easter-eggs/")
    professional = where.startswith("skills/professional-microinteractions/")
    problems = []
    for start, lang, body in fenced_blocks(text):
        if lang in CODE_LANGS:
            found = style_problems(body) + motion_problems(body, allowed) + confetti_problems(body) + lottie_problems(body)
            found += canvas_ref_problems(body) + live_region_problems(body)
            if professional:
                found += status_clear_problems(body) + failure_status_problems(body)
            problems += [f"{where}:{start + n}: {message}" for n, message in found]
    return problems


# Paths and ids; SKILL.md descriptions and when-not-to-use

def path_problems(text, where):
    own = where.split("/")[1] if where.startswith("skills/") else ""
    problems = []
    for number, line in enumerate(text.split("\n"), 1):
        if re.search(r"\.\.[/\\]", line):
            problems.append(f"{where}:{number}: path with a '..' segment")
        for plugin_id in re.findall(r"playful-ui-skills:([A-Za-z0-9_-]+)", line):
            if plugin_id not in SKILL_NAMES:
                problems.append(f"{where}:{number}: unknown plugin id playful-ui-skills:{plugin_id}")
        for other in SKILL_NAMES:
            if other != own and re.search(rf"(?<![\w-])skills/{re.escape(other)}/", line):
                problems.append(f"{where}:{number}: path into another skill's folder skills/{other}/")
    return problems


def description_problems(text, where):
    _keys, values, _body = frontmatter(text, where)
    if "description" not in values:
        return [f"{where}: frontmatter has no description"]
    number = next(n for n, line in enumerate(text.split("\n"), 1) if line.startswith("description:"))
    words = sorted({w.lower() for w in NEGATIONS.findall(values["description"])})
    return [f"{where}:{number}: description contains negation word '{w}'" for w in words]


def when_not_problems(text, where):
    _keys, _values, body = frontmatter(text, where)
    if re.search(r"^#{1,6}\s.*when not to use", body, re.I | re.M):
        return []
    return [f"{where}: no heading containing 'When not to use'"]


def scope_paths(with_guards=False):
    paths = []
    for skill in SCOPE:
        folder = SKILLS / skill
        found = [p for p in list_dir(folder) if p.suffix == ".md"]
        if (folder / "references").is_dir():
            found += [p for p in list_dir(folder / "references") if p.suffix == ".md"]
        paths += found if folder / "SKILL.md" in found else [folder / "SKILL.md"] + found
    if with_guards and GUARDS.is_file():
        paths.append(GUARDS)
    return paths


def over_files(rule, with_guards=False):
    return [p for path in scope_paths(with_guards) for p in rule(read_text(path), rel(path))]


def over_skill_files(rule):
    return [p for skill in SCOPE for p in rule(read_text(SKILLS / skill / "SKILL.md"), f"skills/{skill}/SKILL.md")]


class RealFiles(unittest.TestCase):
    def assert_clean(self, problems):
        if problems:
            self.fail("\n".join(problems))

    def rows(self, where):
        self.assert_clean(required_problems(read_text(SKILLS.parent / where), where, REQUIRED[where]))

    def test_decision_trees_list_the_six_steps_in_order(self):
        self.assert_clean(over_files(tree_problems))

    def test_patterns_follow_the_pattern_structure(self):
        where = "skills/playful-ui/references/patterns.md"
        self.assert_clean(pattern_problems(read_text(SKILLS.parent / where), where))

    def test_code_blocks_follow_snippet_rules(self):
        self.assert_clean(over_files(code_problems))

    def test_paths_and_ids_resolve(self):
        self.assert_clean(over_files(path_problems, with_guards=True))

    def test_skill_descriptions_are_well_formed(self):
        self.assert_clean(over_skill_files(description_problems))

    def test_skills_state_when_not_to_use(self):
        self.assert_clean(over_skill_files(when_not_problems))

    def test_playful_ui_skill_content_rows(self):
        self.rows("skills/playful-ui/SKILL.md")

    def test_professional_microinteractions_skill_content_rows(self):
        self.rows("skills/professional-microinteractions/SKILL.md")

    def test_website_easter_eggs_skill_content_rows(self):
        self.rows("skills/website-easter-eggs/SKILL.md")

    def test_patterns_content_rows(self):
        self.rows("skills/playful-ui/references/patterns.md")


PUI = "skills/playful-ui/references/x.md"
WEE = "skills/website-easter-eggs/references/x.md"
PMI = "skills/professional-microinteractions/references/x.md"
MOTION_GOOD = """```jsx
import { LazyMotion, domAnimation, m, MotionConfig } from "motion/react";
export const Box = () => (
  <MotionConfig reducedMotion="user">
    <LazyMotion features={domAnimation}>
      <m.div animate={{ opacity: 1 }} />
    </LazyMotion>
  </MotionConfig>
);
```"""
CLEAR_GOOD = """const RESET_MS = 2000;
const [message, setMessage] = useState("");
const timer = useRef(0);
useEffect(() => () => clearTimeout(timer.current), []);
const copy = () => {
  clearTimeout(timer.current);
  setMessage("Copied");
  timer.current = setTimeout(() => setMessage(""), RESET_MS);
};
<span role="status" aria-live="polite">{message}</span>"""
LIVE_TERNARY = """{pending ? (
  <>
    <span role="status" className="visually-hidden">Loading projects</span>
    <div className="row skeleton" aria-hidden="true" />
  </>
) : (
  projects.map((p) => <div key={p.id}>{p.name}</div>)
)}"""
LIVE_GOOD = """<>
  <span role="status" aria-live="polite" className="visually-hidden">{pending ? "Loading projects" : ""}</span>
  <div aria-busy={pending ? "true" : "false"}>
    {pending ? (
      <div className="row skeleton" style={{ height: 48 }} aria-hidden="true" />
    ) : (
      projects.map((p) => <div className="row" key={p.id}>{p.name}</div>)
    )}
  </div>
</>"""
FAIL_COPY_BAD = """const COPY_ERROR = "Copy failed. Select the link and copy it manually.";
const [message, setMessage] = useState("");
let result = "Copied";
result = COPY_ERROR;
setMessage(result);
<span role="status" aria-live="polite">{message}</span>"""
FAIL_TOGGLE_BAD = """const [status, setStatus] = useState("");
const [error, setError] = useState("");
setStatus("Setting not saved. Try again.");
<span role="status" aria-live="polite">{status}</span>
<span role="alert">{error}</span>"""
FAIL_CONST_BAD = """const SAVE_ERROR = "Setting not saved. Try again.";
const [status, setStatus] = useState("");
setStatus(ok ? "Setting saved" : SAVE_ERROR);
<span role="status">{status}</span>
<span role="alert"></span>"""
FAIL_SAVE_BAD = """<p role="status" aria-live="polite">
  {state === "saving" && "Saving"}
  {state === "error" && "Not saved. Check your connection and edit again to retry."}
</p>"""
FAIL_COPY_GOOD = """const RESET_MS = 2000;
const COPY_ERROR = "Copy failed. Select the link and copy it manually.";
const [message, setMessage] = useState("");
const [error, setError] = useState("");
const timer = useRef(null);
useEffect(() => () => clearTimeout(timer.current), []);
clearTimeout(timer.current);
setMessage(copied ? "Copied" : "");
setError(copied ? "" : COPY_ERROR);
if (copied) timer.current = setTimeout(() => setMessage(""), RESET_MS);
<span role="status" aria-live="polite">{message}</span>
<span role="alert">{error}</span>"""
FAIL_SAVE_GOOD = """<>
  <p role="status" aria-live="polite">
    {state === "saved" && "Saved"}
  </p>
  <p role="alert">
    {state === "error" && "Not saved. Check your connection and edit again to retry."}
  </p>
</>"""
TREE_GOOD = """## Library decision tree

1. **Plain CSS** for hover.
2. **View Transitions API**. Step up when pages change.
3. **@formkit/auto-animate**. Step up when lists change.
4. **Motion** (LazyMotion + m). Step up when gestures matter.
5. **canvas-confetti**. Step up when a goal lands.
6. **dotLottie**. Step up when art is needed.
"""


def fence(lang, body):
    return f"```{lang}\n{body}\n```"


def pattern_text(drop=None, **changes):
    """Eleven valid pattern sections; `drop` removes a bullet label, `changes` replaces a label's text."""
    parts = ["## Patterns"]
    for number, name in enumerate(PATTERNS, 1):
        parts += ["", f"### {number}. {name}", ""]
        for label in LABELS:
            text = "playful-ui-skills:playful-ui" if label == "Owner" else "Visible text and ARIA" if label == "Accessibility" else "Some text."
            text = changes.get(label.replace(" ", "_"), text)
            if label != drop:
                parts.append(f"- **{label}:** {text}")
    return "\n".join(parts) + "\n"


def skill_text(description, body="## When not to use\n\nText.\n"):
    return f"---\nname: a\ndescription: {description}\nlicense: MIT\n---\n{body}"


class RuleFixtures(unittest.TestCase):
    """Each rule runs on a bad and a good fixture; the docstring names the wrong content a test catches."""

    def assert_problem(self, problems, word):
        self.assertNotEqual(problems, [])
        self.assertIn(word, str(problems))

    def test_code_style_rules(self):
        """Catches `transition: all 200ms`, a width transition, a layout property in @keyframes or a Motion prop."""
        bad = {
            "transition on all": (fence("css", ".a { transition: all 200ms; }"), "all properties"),
            "transition-property all": (fence("css", ".a { transition-property: all; }"), "all properties"),
            "width transition": (fence("css", ".a { transition: width 200ms ease; }"), "layout property"),
            "keyframes layout": (fence("css", "@keyframes g {\n from { width: 0 }\n to { width: 9px }\n}"), "@keyframes"),
            "motion prop layout": (fence("jsx", "<m.div animate={{ marginLeft: 4 }} />"), "Motion prop"),
        }
        for label, (text, word) in bad.items():
            with self.subTest(label):
                self.assert_problem(code_problems(text, WEE), word)
        self.assertIn(f"{WEE}:2:", code_problems(bad["transition on all"][0], WEE)[0])
        good = fence("css", ".a { transition: transform 200ms, opacity 200ms; line-height: 1 }\n"
                     "@keyframes g { from { transform: scale(0) } to { transform: scale(1) } }")
        self.assertEqual(code_problems(good, PUI), [])

    def test_code_rules_scan_fenced_code_only(self):
        """Catches scanning prose, which must be able to say 'never `transition: all`'."""
        text = "Never use `transition: all`.\n\n" + fence("css", ".a { transition: opacity 1s }") + "\n"
        self.assertEqual(code_problems(text, PUI), [])
        self.assertEqual(code_problems(fence("bash", "transition: all"), PUI), [])

    def test_motion_snippet_rule(self):
        """Catches a snippet using <motion.div>, missing LazyMotion or the reducedMotion config, or kept outside the easter-egg skill."""
        bad = fence("jsx", 'import { motion } from "motion/react";\nconst a = <motion.div animate={{ opacity: 1 }} />;')
        problems = code_problems(bad, WEE)
        for word in ("<motion.", "LazyMotion", "<m.", "reducedMotion"):
            self.assert_problem(problems, word)
        self.assertEqual(code_problems(MOTION_GOOD, WEE), [])

    def test_motion_features_module_rule(self):
        """A features-only module passes; anything more, or the same module outside the easter-egg skill, does not."""
        features = '// motion-features.js\nimport { domAnimation } from "motion/react";\n\nexport default domAnimation;'
        self.assertEqual(code_problems(fence("js", features), WEE), [])
        self.assert_problem(code_problems(fence("js", features), PUI), "outside")
        extra = features + '\nexport const Box = () => <motion.div animate={{ opacity: 1 }} />;'
        self.assert_problem(code_problems(fence("jsx", extra), WEE), "LazyMotion")
        mismatch = 'import { domAnimation } from "motion/react";\nexport default domMax;'
        self.assert_problem(code_problems(fence("js", mismatch), WEE), "LazyMotion")
        self.assert_problem(code_problems(MOTION_GOOD, PUI), "outside skills/website-easter-eggs/")

    def test_confetti_snippet_rule(self):
        """Catches a confetti snippet with a static import, no dynamic import or no disableForReducedMotion."""
        bad = fence("js", 'import confetti from "canvas-confetti";\nconfetti({ particleCount: 40 });')
        problems = code_problems(bad, PUI)
        for word in ("static import", "disableForReducedMotion", 'import("canvas-confetti")'):
            self.assert_problem(problems, word)
        good = fence("js", 'const { default: confetti } = await import("canvas-confetti");\n'
                     "confetti({ disableForReducedMotion: true });")
        self.assertEqual(code_problems(good, PUI), [])

    def test_lottie_snippet_rule(self):
        """Catches a static dotLottie import without setWasmUrl, and an import of bare lottie-web."""
        bad = fence("js", 'import { DotLottie } from "@lottiefiles/dotlottie-web";')
        for word in ("dynamic import", "setWasmUrl"):
            self.assert_problem(code_problems(bad, PUI), word)
        self.assert_problem(code_problems(fence("js", 'import lottie from "lottie-web";'), PUI), "lottie-web")
        good = fence("js", 'const { DotLottie } = await import("@lottiefiles/dotlottie-web");\nDotLottie.setWasmUrl(u);')
        self.assertEqual(code_problems(good, PUI), [])

    def test_decision_tree_rule(self):
        """Catches a tree with canvas-confetti before Motion, a missing 'Step up when', a missing item or a missing tree."""
        self.assertEqual(tree_problems(TREE_GOOD, MAIN_REL), [])
        swapped = TREE_GOOD.replace("**Motion**", "**canvas-confetti**", 1).replace("5. **canvas-confetti**", "5. **Motion**")
        self.assert_problem(tree_problems(swapped, MAIN_REL), "expected 1-6")
        self.assert_problem(tree_problems(TREE_GOOD.replace("Step up when lists", "Use lists"), MAIN_REL), "Step up when")
        self.assert_problem(tree_problems(TREE_GOOD.replace("6. **dotLottie**. Step up when art is needed.\n", ""), MAIN_REL), "[1, 2, 3, 4, 5]")
        self.assert_problem(tree_problems("## Zones\n", MAIN_REL), "decision tree")
        # catches: another file's tree in a different order, and a tree heading with no list
        self.assert_problem(tree_problems(swapped, WEE), "expected 1-6")
        self.assert_problem(tree_problems("### Decision tree\n\nNothing.\n", WEE), "no numbered list")
        self.assertEqual(tree_problems(TREE_GOOD.replace("Step up when", "Move up when"), WEE), [])
        self.assertEqual(tree_problems("No tree here.\n", WEE), [])

    def test_arrow_line_rule(self):
        """Catches an arrow line naming canvas-confetti before Motion."""
        self.assert_problem(tree_problems("CSS -> canvas-confetti -> Motion\n", WEE), "not in order")
        self.assert_problem(tree_problems("CSS → View Transitions → dotLottie → Motion\n", WEE), "not in order")
        self.assertEqual(tree_problems("CSS -> View Transitions -> Motion\n", WEE), [])
        self.assertEqual(tree_problems("Motion -> CSS\n", WEE), [])

    def test_pattern_rules(self):
        """Catches a pattern missing its Reduced motion bullet, a wrong heading, an empty bullet and a bad owner."""
        where = "skills/playful-ui/references/patterns.md"
        self.assertEqual(pattern_problems(pattern_text(), where), [])
        self.assert_problem(pattern_problems(pattern_text(drop="Reduced motion"), where), "Reduced motion")
        self.assert_problem(pattern_problems(pattern_text(Sketch=""), where), "Sketch")
        self.assert_problem(pattern_problems(pattern_text(Accessibility="Fine."), where), "Accessibility")
        self.assert_problem(pattern_problems(pattern_text(Owner="playful-ui-skills:fastapi-milestones"), where), "Owner")
        self.assert_problem(pattern_problems(pattern_text(Owner="none"), where), "Owner")
        self.assert_problem(pattern_problems(pattern_text(Owner="playful-ui-skills:playful-ui and playful-ui-skills:website-easter-eggs"), where), "Owner")
        self.assert_problem(pattern_problems(pattern_text().replace("Magnetic buttons", "Magnets"), where), "heading 2")
        self.assert_problem(pattern_problems(pattern_text().replace("### 11. Seasonal touches", "## End"), where), "heading 11")

    def test_path_and_id_rules(self):
        """Catches a `../` link, a `..\\` link, an unknown plugin id and another skill's folder path."""
        own = "skills/playful-ui/SKILL.md"
        self.assert_problem(path_problems("See [x](../other/SKILL.md).", own), "'..'")
        self.assert_problem(path_problems("See ..\\other.", own), "'..'")
        self.assert_problem(path_problems("Use playful-ui-skills:foo here.", own), "playful-ui-skills:foo")
        self.assert_problem(path_problems("Read skills/website-easter-eggs/SKILL.md", own), "skills/website-easter-eggs/")
        self.assertIn(f"{own}:2:", path_problems("ok\nplayful-ui-skills:foo", own)[0])
        good = "playful-ui-skills:fastapi-milestones. Wait... skills/playful-ui/references and a/b/../c…"
        self.assertEqual(path_problems(good.replace("a/b/../c", ""), own), [])

    def test_description_rule(self):
        """Catches a description containing 'never', "don't" or 'without'."""
        for word in ("never", "don't", "Without", "NOT", "unless"):
            with self.subTest(word):
                self.assert_problem(description_problems(skill_text(f"Use for polish, {word} for tables"), "a.md"), word.lower())
        self.assertEqual(description_problems(skill_text("Use for polish and delight in apps"), "a.md"), [])
        self.assertEqual(description_problems(skill_text("Knowledge of notes"), "a.md"), [])  # whole words only
        self.assert_problem(description_problems("---\nname: a\n---\nbody", "a.md"), "no description")

    def test_when_not_to_use_rule(self):
        """Catches a SKILL.md body without a 'When not to use' heading."""
        self.assert_problem(when_not_problems(skill_text("d", "## Zones\n\nNever mind.\n"), "a.md"), "When not to use")
        self.assertEqual(when_not_problems(skill_text("d", "### When Not To Use it\n"), "a.md"), [])

    def test_required_rows_rule(self):
        """Catches a file lacking required phrases, reporting each missing row on its own line."""
        rows = [("SL-1", "/delight"), ("SL-2", X(r"reduced[- ]motion check")), ("SL-3", "import(")]
        problems = required_problems("nothing here", "a.md", rows)
        self.assertEqual(len(problems), 3)
        self.assertTrue(all("a.md: missing SL-" in p for p in problems))
        self.assertEqual(required_problems("Use /DELIGHT, a Reduced Motion check and import(x)", "a.md", rows), [])

    def test_required_table_matches_shipped_files(self):
        """Catches a REQUIRED table that loses a file or a row family."""
        self.assertEqual(sorted(REQUIRED), ["skills/playful-ui/SKILL.md", "skills/playful-ui/references/patterns.md",
                                            "skills/professional-microinteractions/SKILL.md",
                                            "skills/website-easter-eggs/SKILL.md"])
        self.assertEqual([len(rows) for _, rows in sorted(REQUIRED.items())], [45, 15, 13, 18])

    def test_canvas_ref_rule(self):
        """Catches a canvas with a ref mounted only in one branch of a condition, so the next `src` gets a null canvas."""
        bad = {
            "ternary": "return failed ? (\n    <img src={a} alt=\"x\" />\n  ) : (\n    <canvas ref={canvasRef} aria-hidden=\"true\" />\n  );",
            "and": "{!failed && <canvas ref={canvasRef} />}",
        }
        for label, body in bad.items():
            with self.subTest(label):
                self.assert_problem(code_problems(fence("jsx", body), PUI), "canvas a ref feeds is rendered conditionally")
        good = '<>\n  <canvas ref={canvasRef} hidden={failed} aria-hidden="true" />\n  {failed && <img src={a} alt="x" />}\n</>'
        self.assertEqual(code_problems(fence("jsx", good), PUI), [])

    def test_live_region_rule(self):
        """Catches a status or aria-live element mounted only once it has text, as `{revealed && <span role="status">Hello</span>}` or as a branch of a ternary."""
        bad = {
            "status": '{revealed && <span role="status">Hello from the team.</span>}',
            "aria-live": '{done && (\n  <p aria-live="polite">Saved</p>\n)}',
            "fragment in ternary": LIVE_TERNARY,
            "else branch": '{ready ? null : <p role="status">Loading</p>}',
            "then branch": '{done ? <span aria-live="polite">Saved</span> : null}',
        }
        for label, body in bad.items():
            with self.subTest(label):
                self.assert_problem(code_problems(fence("jsx", body), WEE), "live region mounted only when it has text")
        for good in ('<span role="status" aria-live="polite">{revealed ? "Hello from the team." : ""}</span>',
                     '{failed && <img src={a} alt="x" />}', LIVE_GOOD,
                     '{error && (\n  <p id="email-error" role="alert">Enter an address.</p>\n)}'):
            self.assertEqual(code_problems(fence("jsx", good), WEE), [])

    def test_status_clear_rule(self):
        """Catches status text that never clears after about 2 s, a delay of 200 ms, or a timer not cleared on unmount or before a new status."""
        old = ('const [status, setStatus] = useState("");\n'
               'const save = () => setStatus("Setting saved");\n'
               '<span role="status" aria-live="polite">{status}</span>')
        bad = {
            "never clears": (old, "never clears"),
            "200 ms": (CLEAR_GOOD.replace("2000", "200"), "not 2000"),
            "unmount": (CLEAR_GOOD.replace("useEffect(() => () => clearTimeout(timer.current), []);\n", ""), "on unmount"),
            "before new": (CLEAR_GOOD.replace("clearTimeout(timer.current);\n", ""), "before a new status"),
        }
        for label, (body, word) in bad.items():
            with self.subTest(label):
                self.assert_problem(code_problems(fence("jsx", body), PMI), word)
        self.assertEqual(code_problems(fence("jsx", CLEAR_GOOD), PMI), [])
        self.assertEqual(code_problems(fence("jsx", CLEAR_GOOD), PUI), [])
        self.assertEqual(code_problems(fence("jsx", old), WEE), [])

    def test_failure_status_rule(self):
        """Catches failure copy ("failed", "not saved", "try again") sent to a role="status" element, or in a block that has a status region but no role="alert" or aria-describedby."""
        bad = {
            "no alert": (FAIL_COPY_BAD, ["without an alert region"]),
            "setter literal": (FAIL_TOGGLE_BAD, ["in a status region"]),
            "setter constant": (FAIL_CONST_BAD, ["in a status region"]),
            "inside element": (FAIL_SAVE_BAD, ["in a status region", "without an alert region"]),
        }
        for label, (body, words) in bad.items():
            with self.subTest(label):
                for word in words:
                    self.assert_problem(code_problems(fence("jsx", body), PMI), word)
        for good in (FAIL_COPY_GOOD, FAIL_SAVE_GOOD):
            self.assertEqual(code_problems(fence("jsx", good), PMI), [])
        self.assertEqual(code_problems(fence("jsx", FAIL_SAVE_BAD), WEE), [])


if __name__ == "__main__":
    unittest.main()
