# playful-ui-skills

Four thin Claude Code skills for UI motion and delight in React 18 and 19 apps with a FastAPI back end, in the [Agent Skills](https://agentskills.io/specification) format. They decide where play belongs, how much of it a screen can carry, which library to reach for, and how to keep every moving thing accessible. Professional by default: an interface ships with plain, task-serving feedback, and play is opt-in, earned and skippable.

Author: Abdalraouf Alkabir. Licence: MIT. Repository: [afel6/playful-ui-skills](https://github.com/afel6/playful-ui-skills).

## What it is

- A thin layer on top of skills and libraries that already exist. It adds only what they lack: a safe and forbidden zone matrix, a per-screen motion budget, a lightest-first library decision tree, a 16-pattern catalogue, a tested guards module, a FastAPI milestone contract with a checker, opt-in website easter eggs, and professional microinteractions kept apart from play.
- Composition by name. Visual direction, motion craft and audits come from the skills listed under [Composing with other skills](#composing-with-other-skills); these skills hand off to them by id and never repeat them.
- Original writing. Nothing third-party is copied or bundled: no code, text, assets or rules. Each upstream is credited under [Credits](#credits) with its licence.

## What it is not

- Not a runtime library and not an npm or PyPI package. The guards are one dependency-free ES module you copy into your app; the milestone checker is one standard-library Python script.
- Not a reason to add motion everywhere. Auth, payments, forms, errors, destructive actions and dense data views stay plain.
- No GSAP, no full lottie-web build (it runs `eval`, which a strict Content Security Policy blocks) and no `npx motion-ai` install, which would run code that has not been read.
- No video-rendering skills: video is out of scope for this plugin.
- Not an npm package. `package.json` is private and lists test-only `devDependencies`, pinned and locked in `package-lock.json`, that CI uses to run the recipes. Installing the plugin installs none of them.

## Known gaps

- Browser tests run in Chromium only (Edge locally, Chrome in CI). They assert the DOM, computed styles, reduced motion and console errors. There is no screenshot or visual regression testing, and Firefox and Safari are not run.
- React 18 and 19 are supported, but CI renders the React recipes with React 19.3.1 only.
- Haptics are tested with a stubbed `navigator.vibrate`, plus one real call that Chromium accepts; no device vibration was verified. iOS Safari has no Vibration API.
- Vue, Svelte and React Native are not covered. The recipes are React and plain DOM. Each framework would need a second copy of every recipe with its own CI harness, and React Native has no DOM, CSS animations or View Transitions for the guards and recipes to use.
- The skill descriptions were not changed in 0.2.0, so a prompt about toasts or haptics reaches professional-microinteractions through its own words and the pattern catalogue, and `test_routing.py` has no toast or haptics prompt.
- `@lottiefiles/dotlottie-react` is named in the decision tree as an alternative wrapper, but no recipe uses it, so it is neither pinned nor tested. The tested Lottie recipe uses `@lottiefiles/dotlottie-web`, because `lottieController` needs its player instance. GSAP, a full lottie-web build, react-spring and @use-gesture are deliberately not used: GSAP's licence is not open source, lottie-web's full build runs `eval`, and the other two duplicate Motion and native Pointer Events.
- Recipes are pinned to the versions in `package.json`. A newer library release, such as @lottiefiles/dotlottie-web 0.84.0, is untested until the pin moves.


## Safe and forbidden zones

| Zone | Play |
| --- | --- |
| Empty states and 404 pages | Safe, with a clear status and the action that fills the page |
| Earned success and milestones | Safe when earned; never on routine saves or edits |
| Onboarding and about pages | Safe when short and skippable |
| Marketing and opted-in websites | Safe once the site owner opts in, through website-easter-eggs |
| Control feedback (hover, press, focus, saved) | Professional only, through professional-microinteractions |
| Auth, payments and billing | Forbidden |
| Forms and data entry | Forbidden |
| Error states | Forbidden: recovery copy, at most one brief shake |
| Destructive actions | Forbidden: sober confirmation and a clear undo |
| Dense data tables, grids and analytical views | Forbidden |
| Anything that delays or hides the task | Forbidden |
| Ambient background loops | Avoid: they compete with reading |

The playful-ui skill holds the full matrix, with the rule for each zone.

## The skills

The plugin loads them as `playful-ui-skills:<name>`.

| Skill | Use it when |
| --- | --- |
| `playful-ui-skills:playful-ui` | A product screen needs earned delight: a friendlier empty state or 404, a skippable onboarding moment, or a celebration when a user finishes setup, reaches a goal or keeps a streak. It owns the zones, the motion budget, the decision tree, the pattern catalogue, the guards and the pre-finish checklist. |
| `playful-ui-skills:professional-microinteractions` | A control needs feedback that says the action landed and nothing more: hover and pressed states, a visible focus ring, copy and saved confirmations, skeleton placeholders, a brief error cue with recovery copy. No celebration, no jokes. |
| `playful-ui-skills:website-easter-eggs` | A marketing site, landing page or portfolio whose owner explicitly opted in wants a hidden surprise: a Konami code, a logo secret that still goes home on one click, a console greeting, a seasonal theme with a start and end date. The only skill that may add Motion. |
| `playful-ui-skills:fastapi-milestones` | A FastAPI endpoint should tell the client that a user just earned a milestone, through an optional `meta.milestone_unlocked` hint sent once per user and checked against a small contract. |

## Library decision tree

Start at step 1. Each step up adds weight, so it needs a reason the step below cannot meet.

1. **Plain CSS**: transitions and keyframes on transform and opacity, with a `prefers-reduced-motion` block. Zero bundle.
2. **View Transitions API**: a route or a whole view swaps and the user should see what moved. Zero bundle, feature-checked, skipped under reduced motion.
3. **@formkit/auto-animate**: list children are added, removed or reordered and CSS cannot animate the exit.
4. **Motion (LazyMotion + m, opted-in websites only)**: an opted-in website needs exits, interruptible springs, gestures or a timeline, always under `<MotionConfig reducedMotion="user">`.
5. **canvas-confetti**: an earned milestone deserves a particle burst, loaded by dynamic `import()` with `disableForReducedMotion: true` and run through the confetti guard.
6. **dotLottie**: a bespoke vector illustration cannot be drawn in CSS or SVG; `@lottiefiles/dotlottie-web` or `@lottiefiles/dotlottie-react` by dynamic import, with self-hosted wasm, run through the Lottie guard.

## Install

As a Claude Code plugin, pinned to the release tag, from your shell:

```
claude plugin marketplace add afel6/playful-ui-skills#v0.2.0
claude plugin install playful-ui-skills@playful-ui-skills
```

Or inside a Claude Code session:

```
/plugin marketplace add afel6/playful-ui-skills#v0.2.0
/plugin install playful-ui-skills@playful-ui-skills
```

`#v0.2.0` pins the marketplace to that tag; leave it out to follow the default branch. Start a new session, or run `/reload-plugins`, and the skills appear as `playful-ui-skills:<name>`.

With section-team, give the skills to the frontend section:

```
node "<section-team plugin folder>/scripts/assign-skill.mjs" playful-ui-skills:playful-ui frontend
```

Then repeat that command for each skill the section should use.

Requirements: the guards module needs no install and runs in any modern browser and in Node.js. The milestone checker needs Python 3.10 or later and the standard library only. The libraries in the decision tree are installed by your project when a step calls for them; this plugin bundles none of them.

## Usage

Ask in plain words; the descriptions route the request. Some prompts and the skill each one is meant for:

| Prompt | Skill |
| --- | --- |
| "Make the empty projects page friendlier, with a clear way to create the first project." | playful-ui |
| "Celebrate when a user finishes the setup checklist." | fastapi-milestones for the hint, then playful-ui for the celebration |
| "Add pressed states and a Saved confirmation to the settings page." | professional-microinteractions |
| "Our marketing site opted in: add a Konami code surprise." | website-easter-eggs |

You can also call a skill directly, for example `/playful-ui-skills:playful-ui`.

The milestone checker runs on a saved response or a fixture. From a clone of this repository:

```
python skills/fastapi-milestones/scripts/milestone_check.py response.json
python skills/fastapi-milestones/scripts/milestone_check.py response.json --json
python skills/fastapi-milestones/scripts/milestone_check.py --self-test
```

Exit 0 means the contract holds; 1 means the hint breaks it or the file is not plain JSON (a duplicate key, `NaN` or `Infinity` included); 2 means the file could not be read or judged, or the command line is wrong.

To use the guards, copy `skills/playful-ui/references/guards.mjs` into your app; `skills/playful-ui/references/guards.md` shows how to wire each export in React.

## Composing with other skills

| Need | Compose with |
| --- | --- |
| Personality, motion and audit passes | impeccable: `/delight`, `/animate`, `/onboard`, `/audit` |
| Motion craft: easing, choreography, gestures | the Emil Kowalski skills, such as `emil:animate`, `emil:choreograph`, `emil:gestures` |
| Visual direction for a surface | frontend-design |
| A page that feels alive without play | `section-team:alive-web` |
| Exits, springs and timelines on an opted-in website | Motion through `LazyMotion` and `m`, under `<MotionConfig reducedMotion="user">`, reached only through website-easter-eggs |
| An optional second audit | web-design-guidelines, if you have it installed |

These are named, never installed by the skills.

## SPEC_LOCK.md

[SPEC_LOCK.md](SPEC_LOCK.md) holds the research report the skills were built against, verbatim, with its source link, retrieval date, capture method and sha256. `scripts/tests/test_spec_lock.py` checks the body byte for byte, so the text is never edited. Where the maintainer's decisions differ from the research (for example four skills instead of one, Motion only on opted-in websites, GSAP excluded), the decision wins and [docs/TRACEABILITY.md](docs/TRACEABILITY.md) records it as a deviation row that names the decision. That matrix maps every requirement to a file, an anchor, a test and a status.

## Tests and CI

```
pip install -r scripts/tests/requirements.txt
python -I -m unittest discover -s scripts/tests -v
node --test scripts/tests/guards.test.mjs
npm ci
node --test scripts/tests/recipes.browser.test.mjs
```

- `test_repo.py`: manifests, version, licence, skill layout, frontmatter and `skill.yaml`, the 400-character description limit, references one level deep, and the CI workflow.
- `guards.test.mjs`: the guards module under Node's built-in test runner: reduced motion, milestone validation, confetti gating and dismissal, the Lottie loop limit and off-screen pause, and the Konami opt-in.
- `test_milestone_check.py` and `test_fastapi_example.py`: the milestone checker on shared fixtures, and the FastAPI example run through FastAPI's TestClient, including concurrent first completions that unlock exactly once. FastAPI and HTTPX are test-only dependencies, pinned in `scripts/tests/requirements.txt`.
- `test_skills_content.py`: the decision tree order in the three front-end skills, the pattern structure, and the snippet rules (transform and opacity only, Motion under `MotionConfig`, confetti with reduced motion disabled).
- `test_easter_egg_opt_in.py`: every recipe of website-easter-eggs, the Motion recipe included, reads the `EASTER_EGGS_ENABLED` opt-in flag in its code; an import, a comment or a mention in prose does not count.
- `test_stack_support.py`: each skill that ships React code states React 18 and 19 in its SKILL.md body, and fastapi-milestones states FastAPI 0.162.5 and Python 3.10.
- `test_routing.py`: positive prompts that should reach each skill and negative prompts (auth, payments, forms, errors, dense data views, sites that did not opt in) that must not reach the playful skills. These tests match description words with a small word-overlap router; they run no model and are not a live trigger check, so a model reading the same descriptions may route a prompt differently.
- `recipes.browser.test.mjs`: cuts each recipe out of the reference files and runs it in headless Chromium, through playwright-core, against the versions pinned in `package.json`: canvas-confetti 1.9.4, @lottiefiles/dotlottie-web 0.83.2, motion 15.0.3, @formkit/auto-animate 0.11.0 and React 19.3.1. Every case fails on a console error. The cases are:
  - confetti fires, and is skipped under reduced motion;
  - the dotLottie wasm player loads, and falls back to the still image;
  - Motion LazyMotion;
  - AutoAnimate, which stays off under reduced motion;
  - Konami, copy to clipboard, toast and haptics;
  - the scroll-driven reveal, the page transition and the swipe gesture.

  It uses the system browser (`PW_CHANNEL`, which defaults to `msedge` on Windows and `chrome` elsewhere) and serves everything from 127.0.0.1.
- `test_spec_lock.py`, `test_traceability.py` and `test_notices.py`: the verbatim research report, the traceability matrix, the presence of every credit and licence in this README, SOURCES.md and THIRD_PARTY_NOTICES.md, a SOURCES.md entry for every package a skill's code blocks import, and every test file named in this list and in the changelog.

CI (`.github/workflows/ci.yml`) runs the tests on Windows, Ubuntu and macOS with Python 3.13 and on Ubuntu with Python 3.10; runs the maintainer's `how-to-build-a-skill` checker on each skill on Ubuntu and Windows; runs `claude plugin validate . --strict`; and runs `recipes.browser.test.mjs` in Chrome on Ubuntu after `npm ci`.

## Contributing

Issues and pull requests are welcome. A change keeps these rules: original writing only; every new source or package gets an entry in SOURCES.md with its licence read at the source; every skill keeps a reduced-motion path and text alongside motion; and the whole suite passes. Changes to a skill also update docs/TRACEABILITY.md and CHANGELOG.md.

## Credits

Nothing below is copied or bundled; each project stays under its own licence. SOURCES.md records where each licence was read, and THIRD_PARTY_NOTICES.md holds the notices.

| Upstream | Licence | Use in this plugin | Source |
| --- | --- | --- | --- |
| impeccable (Paul Bakaus) | Apache-2.0 | composed by name: /delight, /animate, /onboard, /audit | [pbakaus/impeccable](https://github.com/pbakaus/impeccable) |
| Emil Kowalski skills | MIT | composed by plugin id, such as emil:animate | [emilkowalski/skills](https://github.com/emilkowalski/skills) |
| alive-web, the section-team skill | MIT | composed as section-team:alive-web | [afel6/section-team](https://github.com/afel6/section-team) |
| alive-web (Daniel Yerushalmi) | MIT | credited as the origin of the alive-web name | [danielyerushalmi/alive-web](https://github.com/danielyerushalmi/alive-web) |
| frontend-design (Anthropic) | Apache-2.0 | composed by name for visual direction | [anthropics/skills](https://github.com/anthropics/skills/tree/main/skills/frontend-design) |
| web-design-guidelines (Vercel) | MIT, as stated in its repository README | named as an optional audit | [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills) |
| React | MIT | the code examples are React components that import its hooks | [react/react](https://github.com/react/react) |
| Motion | MIT | named for opted-in websites only, through LazyMotion | [motiondivision/motion](https://github.com/motiondivision/motion) |
| canvas-confetti | ISC | decision tree step 5 | [catdad/canvas-confetti](https://github.com/catdad/canvas-confetti) |
| @formkit/auto-animate | MIT | decision tree step 3 | [formkit/auto-animate](https://github.com/formkit/auto-animate) |
| dotLottie (@lottiefiles/dotlottie-web, @lottiefiles/dotlottie-react) | MIT | decision tree step 6 | [LottieFiles/dotlottie-web](https://github.com/LottieFiles/dotlottie-web) |
| lottie-web (Airbnb) | MIT | named only to steer away from its full build | [airbnb/lottie-web](https://github.com/airbnb/lottie-web) |
| FastAPI | MIT | test-only dependency of the milestone example | [fastapi/fastapi](https://github.com/fastapi/fastapi) |
| HTTPX | BSD-3-Clause | test-only dependency of the milestone example | [encode/httpx](https://github.com/encode/httpx) |
| WCAG 2.2 (W3C) | W3C Document License | success criteria 2.2.2, 2.3.1 and 2.3.3 cited by number | [w3.org/TR/WCAG22](https://www.w3.org/TR/WCAG22/) |
| GSAP | proprietary (Standard "No Charge" licence) | excluded: not OSI-approved and not in the decision tree | [npm: gsap](https://www.npmjs.com/package/gsap) |

## Licence

MIT. See [LICENSE](LICENSE). Copyright (c) 2026 Abdalraouf Alkabir.
