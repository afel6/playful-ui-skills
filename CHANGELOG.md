# Changelog

## 0.2.0 (2026-12-16)

The recipes are now run against the real libraries, and the guidance covers five more motion patterns. The plan is in `docs/SPEC_LOCK-0.2.0.md`.

- **Real-library tests:** `scripts/tests/recipes.browser.test.mjs` (18 cases) cuts each recipe out of the reference files and runs it in headless Chromium through playwright-core against pinned canvas-confetti 1.9.4, @lottiefiles/dotlottie-web 0.83.2, motion 15.0.3, @formkit/auto-animate 0.11.0 and React 19.3.1. It checks reduced motion, the rendered result and console errors. These are DOM and computed-style assertions, with no screenshots.
- **New guidance (patterns 12 to 16, safe motion first):**
  - scroll-driven reveals (CSS `animation-timeline: view()`);
  - toasts and notifications;
  - haptics, with the Vibration API's platform limits;
  - page transitions (`swapView` and `@view-transition`);
  - drag and swipe gestures (`swipeToDismiss`, with a button alternative).
  Each has a recipe and a browser test. There is also a tested AutoAnimate list recipe.
- **Fixed:** the Motion recipe imported `./motion-features.js` without showing it; that module is now in the recipes. The Motion snippet rule in `test_skills_content.py` now accepts a module that only re-exports `domAnimation` or `domMax`; such a module has no components for the LazyMotion rules to check.
- **Tests:** `scripts/tests/` holds the new `recipes.browser.test.mjs` beside `test_repo.py`, `guards.test.mjs`, `test_milestone_check.py`, `test_fastapi_example.py`, `test_skills_content.py`, `test_easter_egg_opt_in.py`, `test_stack_support.py`, `test_routing.py`, `test_spec_lock.py`, `test_traceability.py` and `test_notices.py`.
- **Repository:** a private `package.json` and `package-lock.json` hold the test-only dependencies; the plugin installs none of them. CI adds a `recipes-browser` job (Chrome on Ubuntu, after `npm ci`).
- **Known gaps:** the README lists what is still untested or out of scope: visual regression, Firefox and Safari, React 18 in CI, device haptics, and Vue, Svelte and React Native.

## 0.1.0 (2026-12-15)

First release: a Claude Code plugin of four thin skills for playful and professional UI motion in React 18 and 19 apps with a FastAPI back end. Built against the research report in `SPEC_LOCK.md`; `docs/TRACEABILITY.md` maps every requirement to a file, a test and a status, and records where the maintainer's decisions differ from the research.

- **Skills:** `playful-ui` (zone matrix, motion budget, lightest-first library decision tree, 11-pattern catalogue, guards, pre-finish checklist), `professional-microinteractions` (task-serving control feedback with its own safe and forbidden rules), `website-easter-eggs` (Konami code, logo secrets, console greeting and seasonal themes on opted-in websites only; the only skill that may add Motion, through LazyMotion) and `fastapi-milestones` (the milestone contract, a checker and a runnable example). The plugin loads them as `playful-ui-skills:<name>`.
- **Guards:** `skills/playful-ui/references/guards.mjs`, one dependency-free ES module: `prefersReducedMotion`, `isValidMilestone`, `shouldCelebrate`, `createConfettiGate` (earned only, rate-limited, capped per session, ended by Escape and before 5 s), `lottieController` (stops after 3 loops, pauses off-screen, holds a static frame under reduced motion, falls back on a load error) and `createKonamiListener` (opted-in websites only; ignores typing, modifiers and repeats; never cancels a default action). The Lottie guard uses only the player calls of @lottiefiles/dotlottie-web 0.83.2.
- **Milestone contract:** an optional `meta.milestone_unlocked` hint with exactly `id`, `kind`, `dedupe_key`, `occurred_at` and `celebrate`; no personal data, no free text; sent once per user and `dedupe_key`. `skills/fastapi-milestones/scripts/milestone_check.py` checks a response or a milestone object (exit 0, 1 or 2; `--json`, `--self-test`; standard library only, Python 3.10 or later).
- **Tests:** `scripts/tests/` holds `test_repo.py` (manifests, layout, frontmatter, `skill.yaml`, CI workflow), `guards.test.mjs` (the guards under `node --test`), `test_milestone_check.py` with shared valid and invalid milestone fixtures that the Python checker and the JavaScript guard judge alike, `test_fastapi_example.py` (the example under FastAPI's TestClient, including concurrent first completions that unlock once), `test_skills_content.py` (decision tree order, pattern structure, snippet rules), `test_easter_egg_opt_in.py` (every website easter egg recipe, Motion included, reads the opt-in flag in its code), `test_stack_support.py` (React 18 and 19 stated in each skill that ships React code; FastAPI 0.162.5 and Python 3.10 in fastapi-milestones), `test_routing.py` (word-overlap routing of positive and negative prompts; it runs no model), `test_spec_lock.py` (the research report byte for byte), `test_traceability.py` (the matrix, its anchors and test ids) and `test_notices.py` (every credit and licence in README.md, SOURCES.md and THIRD_PARTY_NOTICES.md, a SOURCES.md entry for every package the skills' code blocks import, the README sections, this entry and the test files it names).
- **CI:** GitHub Actions runs the tests on Windows, Ubuntu and macOS with Python 3.13 and on Ubuntu with Python 3.10, the `how-to-build-a-skill` checker on each skill on Ubuntu and Windows, and `claude plugin validate . --strict`.
- **Repository:** LICENSE (MIT), VERSION, README.md, `SPEC_LOCK.md` (the verbatim research report with its sha256), `SOURCES.md` and `THIRD_PARTY_NOTICES.md` (each upstream, its licence and where it was read), `docs/TRACEABILITY.md`.
