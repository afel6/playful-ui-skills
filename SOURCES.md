# Sources and licences

Nothing third-party is copied or bundled in 0.1.0: no code, text, assets or rules. The skills compose other skills by name, name the libraries a project may install, and cite the sources below. Each source stays under its own terms; [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) gives the credit for each upstream project the skills compose or name, and for WCAG 2.2. The Credits table of [README.md](README.md) lists the same projects with their licences.

Each entry is one top-level bullet, in the format of the `how-to-build-a-skill` standard: the link, the licence or terms, how the source is used, `Cited in:` with the skills or files that use it, and a status that says what was opened. Every GitHub link in the skills, and every package in an install command or code block there, must have an entry here. CI checks both: the job `skill-build-standard` checks each skill's links and install commands (SBC-11), and `scripts/tests/test_notices.py` checks every package that a code block in the skills imports or requires.

Licences were read on 2026-12-15 at the primary source: the repository's LICENSE file through GitHub's licence API (`gh api repos/<owner>/<repo>/license`), the npm registry (`npm view <package> license`) or PyPI's JSON metadata. Where only the licence identifier was read, the status says so.

## Research the skills are built against

- **Playful UI micro-interactions and easter eggs for React and FastAPI dashboards (Gemini Deep Research report)**
  https://share.gemini.google/oQjtMPjZ0LZ1
  Terms: the maintainer's own research output, shared at the public link above and reproduced verbatim in `SPEC_LOCK.md`. The third-party pages its citation chips point to were not captured, so no claim is traced through them.
  Use: the requirements in `docs/TRACEABILITY.md`; timings, budgets and library notes the skills quote name their SPEC_LOCK line.
  Cited in: `SPEC_LOCK.md`, `docs/TRACEABILITY.md`, `README.md`, `playful-ui`, `professional-microinteractions`, `website-easter-eggs`.
  Status: captured 2026-12-15 by the method SPEC_LOCK.md describes; its sha256 is recorded there and checked by `scripts/tests/test_spec_lock.py`.

## Skills composed by name (nothing copied)

- **impeccable (Paul Bakaus)**
  https://github.com/pbakaus/impeccable
  Licence: Apache-2.0. The repository also has a NOTICE.md; anything reused would carry it and the licence.
  Use: its /delight, /animate, /onboard and /audit commands are named as hand-offs; nothing is reused.
  Cited in: `playful-ui`, `README.md`.
  Status: verified 2026-12-15 (GitHub licence API, LICENSE copyright line, NOTICE.md present).
- **Emil Kowalski skills (emilkowalski/skills)**
  https://github.com/emilkowalski/skills
  Licence: MIT.
  Use: its skills are named by plugin id (for example `emil:animate`, `emil:choreograph`, `emil:gestures`); nothing is reused.
  Cited in: `playful-ui`, `README.md`.
  Status: verified 2026-12-15 (GitHub licence API, LICENSE copyright line).
- **alive-web, the section-team skill (afel6/section-team)**
  https://github.com/afel6/section-team
  Licence: MIT.
  Use: named by plugin id `section-team:alive-web`; nothing is reused. Its own SKILL.md says it copies no third-party text.
  Cited in: `playful-ui`, `README.md`.
  Status: verified 2026-12-15 (GitHub licence API, LICENSE copyright line, skills/alive-web/SKILL.md sources line).
- **alive-web (Daniel Yerushalmi)**
  https://github.com/danielyerushalmi/alive-web
  Licence: MIT.
  Use: credited as the origin of the alive-web name; nothing is reused.
  Cited in: `README.md` and `THIRD_PARTY_NOTICES.md` (credits only); no skill names it.
  Status: verified 2026-12-15 (GitHub licence API, LICENSE copyright line). The research could not verify this licence (SPEC_LOCK L494–L502).
- **frontend-design (Anthropic, anthropics/skills)**
  https://github.com/anthropics/skills/blob/main/skills/frontend-design/LICENSE.txt
  Licence: Apache-2.0, in the skill's own LICENSE.txt; the anthropics/skills repository has licences per skill, not one at its root.
  Use: named as a hand-off for visual direction; nothing is reused.
  Cited in: `playful-ui`, `README.md`.
  Status: verified 2026-12-15 (LICENSE.txt opened through the GitHub contents API; the root licence API returns 404).
- **web-design-guidelines (Vercel, vercel-labs/agent-skills)**
  https://github.com/vercel-labs/agent-skills
  Licence: MIT, stated in the "## License" section of the repository README; the repository holds no separate LICENSE file, and GitHub's licence API returns 404.
  Use: named only as an optional audit in the pre-finish checklist; nothing is reused or installed.
  Cited in: `playful-ui`, `README.md`.
  Status: verified 2026-12-15 (README and file list opened through the GitHub API). Because the licence rests on a README statement alone, the skill never tells the reader to install it.

## Libraries the skills name (installed by the user's project, never bundled)

- **React (npm package `react`)**
  https://github.com/react/react
  Licence: MIT (npm registry and repository LICENSE agree).
  Use: the code examples are React components for React 18 and 19; they import hooks from `react`.
  Cited in: `playful-ui`, `professional-microinteractions`, `website-easter-eggs`, `README.md`.
  Status: verified 2026-12-15 (`gh api repos/react/react/license`: MIT, LICENSE copyright line "Meta Platforms, Inc. and affiliates"; `npm view react`: MIT, latest version 19.3.1, repository react/react; `npm view react@18.3.1 license`: MIT). The former address facebook/react redirects to react/react: GitHub returns the same repository id for both.
- **canvas-confetti (npm package `canvas-confetti`)**
  https://github.com/catdad/canvas-confetti
  Licence: ISC (npm registry and repository LICENSE agree).
  Use: the confetti step of the decision tree, imported dynamically with `disableForReducedMotion: true`.
  Cited in: `playful-ui`, `README.md`.
  Status: verified 2026-12-15 (`npm view canvas-confetti`: ISC, version 1.9.4, repository catdad/canvas-confetti; GitHub licence API: ISC).
- **@formkit/auto-animate (npm package `@formkit/auto-animate`)**
  https://github.com/formkit/auto-animate
  Licence: MIT (npm registry and repository LICENSE agree).
  Use: the list-transition step of the decision tree.
  Cited in: `playful-ui`, `README.md`.
  Status: verified 2026-12-15 (`npm view @formkit/auto-animate`: MIT, version 0.11.0, repository formkit/auto-animate; GitHub licence API: MIT).
- **Motion (npm package `motion`, imported from `motion/react`)**
  https://github.com/motiondivision/motion
  Licence: MIT (npm registry and repository LICENSE.md agree).
  Use: only on opted-in websites, as `LazyMotion` with `m` under `MotionConfig reducedMotion="user"`.
  Cited in: `website-easter-eggs`, `playful-ui`, `README.md`.
  Status: verified 2026-12-15 (`npm view motion`: MIT, version 15.0.2, repository motiondivision/motion; GitHub licence API: MIT).
- **dotLottie web player (npm package `@lottiefiles/dotlottie-web`)**
  https://github.com/LottieFiles/dotlottie-web
  Licence: MIT (npm registry and repository LICENSE agree).
  Use: the last step of the decision tree, imported dynamically with a self-hosted WASM file. The Lottie guard uses only the player calls of this version: version checked 0.83.2.
  Cited in: `playful-ui`, `README.md`.
  Status: verified 2026-12-15 (`npm view @lottiefiles/dotlottie-web`: MIT, version 0.83.2, repository LottieFiles/dotlottie-web; GitHub licence API: MIT).
- **dotLottie React component (npm package `@lottiefiles/dotlottie-react`)**
  https://github.com/LottieFiles/dotlottie-web
  Licence: MIT (npm registry; same repository as the web player).
  Use: the React form of the dotLottie step.
  Cited in: `playful-ui`, `README.md`.
  Status: verified 2026-12-15 (`npm view @lottiefiles/dotlottie-react`: MIT, version 0.22.3, repository LottieFiles/dotlottie-web).
- **lottie-web (Airbnb)**
  https://github.com/airbnb/lottie-web
  Licence: MIT (repository LICENSE.md).
  Use: named only to say that its full build is avoided (it uses eval, which breaks a strict Content Security Policy) and that its lottie_light build is the fallback when expressions are absent.
  Cited in: `playful-ui`, `README.md`.
  Status: verified 2026-12-15 (GitHub licence API, LICENSE.md copyright line). The research could not verify this licence (SPEC_LOCK L330).

## Python packages for the FastAPI example

- **FastAPI (PyPI package `fastapi`)**
  https://github.com/fastapi/fastapi
  Licence: MIT (PyPI metadata and repository LICENSE agree).
  Use: the milestone example and its test; a test-only dependency in `scripts/tests/requirements.txt`, pinned to version 0.162.5, a release that installs on Python 3.10 (CI's lowest Python).
  Cited in: `fastapi-milestones`, `playful-ui`, `README.md`.
  Status: verified 2026-12-15 (PyPI JSON for 0.162.5: licence MIT, Requires-Python >=3.10; PyPI JSON for 0.168.1: Requires-Python >=3.11; GitHub licence API: MIT).
- **HTTPX (PyPI package `httpx`)**
  https://github.com/encode/httpx
  Licence: BSD-3-Clause (PyPI metadata and repository LICENSE.md agree).
  Use: the client behind FastAPI's TestClient in the example's test; a test-only dependency.
  Cited in: `fastapi-milestones`, `README.md`.
  Status: verified 2026-12-15 (PyPI JSON: BSD-3-Clause, version 0.29.0; GitHub licence API: BSD-3-Clause, LICENSE.md copyright line).

## Standards and specifications

- **Web Content Accessibility Guidelines (WCAG) 2.2, W3C Recommendation of 12 December 2024**
  https://www.w3.org/TR/WCAG22/
  Terms: W3C Document License, as the document's own copyright notice states.
  Use: success criteria 2.2.2 (Pause, Stop, Hide: the five-second limit), 2.3.1 (Three Flashes or Below Threshold) and 2.3.3 (Animation from Interactions) are cited by number and name; no text is copied.
  Cited in: `playful-ui`, `website-easter-eggs`, `README.md`.
  Status: verified 2026-12-15 (opened the first part of the Recommendation: title, status, copyright notice and the three criteria).
- **Interaction to Next Paint (INP), web.dev**
  https://web.dev/articles/inp
  Terms: a Google web.dev article; its footer licence statement was not part of the text fetched, so only the figure and the link are cited and nothing is copied.
  Use: the threshold of 200 milliseconds or less for good responsiveness, measured at the 75th percentile of page loads.
  Cited in: `playful-ui`, `professional-microinteractions`.
  Status: verified 2026-12-15 (article text opened; footer terms not seen).
- **Agent Skills specification**
  https://agentskills.io/specification
  Licence: Apache-2.0 (the agentskills/agentskills repository).
  Use: the folder layout and frontmatter fields; nothing copied.
  Cited in: `README.md`.
  Status: licence verified 2026-12-15 (GitHub licence API on agentskills/agentskills); the specification page itself was not opened in this release.

## CI only

- **actions/checkout, actions/setup-python, actions/setup-node**
  https://github.com/actions
  Licence: MIT (each repository: actions/checkout, actions/setup-python, actions/setup-node).
  Use: check out the repository and set up Python and Node.js in the CI jobs, at pinned commits.
  Cited in: `.github/workflows/ci.yml`.
  Status: verified 2026-12-15 (GitHub licence API on each repository).
- **afel6/afel6-ai-engineering-skills (the `how-to-build-a-skill` checker)**
  https://github.com/afel6/afel6-ai-engineering-skills
  Licence: MIT (the repository's LICENSE file), from the same maintainer.
  Use: its `skill-build-check.py` checks each skill in CI, at the commit pinned in ci.yml; not redistributed.
  Cited in: `.github/workflows/ci.yml`, `README.md`.
  Status: verified 2026-12-15 (GitHub licence API).
- **Claude Code CLI (npm package `@anthropic-ai/claude-code`), run with npx for `claude plugin validate`**
  https://www.npmjs.com/package/@anthropic-ai/claude-code
  Terms: proprietary; the package's LICENSE.md reserves all rights to Anthropic PBC and puts use under Anthropic's legal agreements, and its README points to Anthropic's Commercial Terms of Service.
  Use: `claude plugin validate . --strict` in CI, at the version pinned in ci.yml; not redistributed.
  Cited in: `.github/workflows/ci.yml`, `README.md`.
  Status: verified 2026-12-15 (`npm view @anthropic-ai/claude-code license`: "SEE LICENSE IN README.md", latest version 2.1.347; LICENSE.md and README.md of 2.1.347 read through unpkg.com).

## Considered and not used

- **GSAP (npm package `gsap`)**
  https://www.npmjs.com/package/gsap
  Licence: proprietary, the Standard "No Charge" licence at https://gsap.com/standard-license, as the npm registry entry names it.
  Use: excluded; it is not OSI-approved and not in the decision tree (decision D8).
  Cited in: `docs/TRACEABILITY.md` (SL-20), `README.md`, `THIRD_PARTY_NOTICES.md`.
  Status: registry entry read 2026-12-15 (`npm view gsap`, version 3.15.1); the licence page itself was not opened.
- **Motion's agent skill (npm package `motion-ai`)**
  https://www.npmjs.com/package/motion-ai
  Licence: MIT (npm registry, version 14.5.0; its repository is motiondivision/ai-kit, for which GitHub's licence API returns 404).
  Use: not installed, because `npx motion-ai` runs code that has not been read (decision D3).
  Cited in: `website-easter-eggs`, `docs/TRACEABILITY.md` (SL-50), `README.md`.
  Status: registry entry read 2026-12-15 (`npm view motion-ai`); the package contents were not opened.
- **taste-skill (Leonxlnx/taste-skill)**
  https://github.com/Leonxlnx/taste-skill
  Licence: MIT.
  Use: not composed (decision D12).
  Cited in: `docs/TRACEABILITY.md` (SL-52).
  Status: verified 2026-12-15 (GitHub licence API); the skill's contents were not opened.
- **ui-ux-pro-max (nextlevelbuilder/ui-ux-pro-max-skill)**
  https://github.com/nextlevelbuilder/ui-ux-pro-max-skill
  Licence: MIT.
  Use: not composed (decision D12).
  Cited in: `docs/TRACEABILITY.md` (SL-52).
  Status: verified 2026-12-15 (GitHub licence API); the skill's contents were not opened.
