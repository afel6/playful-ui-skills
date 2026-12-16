# SPEC_LOCK 0.2.0: real-library recipe tests, browser checks, more motion coverage

Written before any 0.2.0 code. `SPEC_LOCK.md` (0.1.0) stays byte-for-byte as it is: `test_spec_lock.py` locks it.

## Scope

1. Pin the libraries the recipes import and run the recipes against them in CI: Motion (`motion`), canvas-confetti, dotLottie (`@lottiefiles/dotlottie-web`) and AutoAnimate (`@formkit/auto-animate`). The Lottie recipes use dotLottie, not lottie-web: the full lottie-web build runs `eval` (see README "What it is not"), so lottie-web is not pinned.
2. Headless browser tests, run with playwright-core against a system Chromium (Edge locally, Chrome on the CI runner). They cover:
   - reduced motion honoured;
   - the confetti recipe and the microinteraction recipes rendering;
   - no console errors.
   No visual regression or screenshots: the tests are DOM and computed-style assertions, and the README says so.
3. New guidance, safe motion first: scroll-driven reveals, toasts and notifications, haptics (with platform limits), page transitions, and drag and swipe gestures. Each gets a pattern entry, a recipe and a browser test.
4. Vue, Svelte and React Native stay out: a known gap, with the reason given in the README.
5. README and CHANGELOG are updated honestly, VERSION and manifests go to 0.2.0, and a tag and GitHub release follow.

## Licence checks (npm registry metadata, 2026-12-16)

| Package | Version pinned | Licence | Why |
| --- | --- | --- | --- |
| motion | 15.0.3 | MIT | Motion recipe |
| canvas-confetti | 1.9.4 | ISC | confetti recipe (the version guards.mjs names) |
| @lottiefiles/dotlottie-web | 0.83.2 | MIT | Lottie recipe (the version guards.mjs names) |
| @formkit/auto-animate | 0.11.0 | MIT | AutoAnimate recipe |
| react, react-dom | 19.3.1 | MIT | renders the React recipes |
| esbuild | 0.28.2 | MIT | bundles recipes for the browser |
| playwright-core | 1.66.0 | Apache-2.0 | drives the system browser; downloads no browser |

All of these are `devDependencies` of a `"private": true` `package.json`, with `package-lock.json` committed. The plugin installs no npm package for its users, and the skills do not need Node.

## Tests first

- Red: `scripts/tests/recipes.browser.test.mjs` is written first. It extracts each recipe fence from the reference files by a signature string, bundles it with esbuild against the pinned packages, and runs it in the browser. Every new recipe's case fails with "recipe not found" until the recipe exists.
- Green: the new recipes are added and the cases pass. The 191 Python tests and 384 Node guard tests stay green.
- No network at test time: the test serves the bundle, the dotLottie wasm and the animation JSON from a local server on 127.0.0.1. Network is used only by `npm ci` in the CI install step.

## Version and release

- VERSION, `plugin.json` and `marketplace.json` go to 0.2.0, with a CHANGELOG entry and the README install pin set to `#v0.2.0`.
- CI must pass on the final commit before tag `v0.2.0` and the GitHub release.
- The install is verified from the tag: first in a sandbox config dir with the official CLI (`marketplace add`, `install`, `details`), then on the real install through the same CLI. A guard block on any step stops that step, and the block is reported with its evidence.

## Rollback

- Before the merge: delete branch `feat/v0.2.0`.
- After the release: `claude plugin marketplace remove playful-ui-skills`, then `claude plugin marketplace add afel6/playful-ui-skills#v0.1.0` and `claude plugin install playful-ui-skills@playful-ui-skills`. The v0.1.0 tag and release stay.

## Stop conditions

- Weekly usage at 97% or above, or the context forces a compact: commit the work in progress to `feat/v0.2.0`, push it, write a handover note with the exact remaining steps, and report.
- CI red on a cycle: at most 2 fix cycles in scope, then checkpoint and report.
- A guard block: stop that item and report it with the evidence.
