# Third-party notices

playful-ui-skills is licensed under the MIT License (see LICENSE). Copyright (c) 2026 Abdalraouf Alkabir.

Release 0.1.0 reuses nothing from the projects below: no code, text, assets or rules are copied or bundled. The skills compose the skills below by name, name the libraries a project may install, and cite the standards by number. Each project stays under its own licence; if a later release reuses any of it, that release keeps the upstream copyright, licence and NOTICE text here. Where each licence was read is in SOURCES.md.

## impeccable

- Licence: Apache License 2.0; the repository also ships a NOTICE.md.
- Use in 0.1.0: referenced by name only (/delight, /animate, /onboard, /audit). Reused: nothing.
- Credit: impeccable by Paul Bakaus, https://github.com/pbakaus/impeccable (Copyright 2025 Paul Bakaus).

## Emil Kowalski skills

- Licence: MIT License.
- Use in 0.1.0: referenced by plugin id only (for example emil:animate, emil:choreograph, emil:gestures). Reused: nothing.
- Credit: skills by Emil Kowalski, https://github.com/emilkowalski/skills (Copyright (c) 2026 Emil Kowalski).

## alive-web (section-team)

- Licence: MIT License.
- Use in 0.1.0: referenced by plugin id section-team:alive-web only. Reused: nothing.
- Credit: the alive-web skill of section-team, https://github.com/afel6/section-team (Copyright (c) 2026 Raouf).

## alive-web (Daniel Yerushalmi)

- Licence: MIT License.
- Use in 0.1.0: credited as the origin of the alive-web name. Reused: nothing.
- Credit: alive-web by Daniel Yerushalmi, https://github.com/danielyerushalmi/alive-web (Copyright (c) 2026 Daniel Yerushalmi).

## frontend-design

- Licence: Apache License 2.0 (the skill's own LICENSE.txt in anthropics/skills).
- Use in 0.1.0: referenced by name only. Reused: nothing.
- Credit: frontend-design by Anthropic, https://github.com/anthropics/skills/tree/main/skills/frontend-design.

## web-design-guidelines

- Licence: MIT, as stated in the README of vercel-labs/agent-skills; the repository holds no separate LICENSE file.
- Use in 0.1.0: named as an optional audit only; never installed by these skills. Reused: nothing.
- Credit: web-design-guidelines by Vercel, https://github.com/vercel-labs/agent-skills.

## React

- Licence: MIT License.
- Use in 0.1.0: the npm package react is named in the code examples, which import its hooks; not a dependency. Reused: nothing.
- Credit: React, https://github.com/react/react (Copyright (c) Meta Platforms, Inc. and affiliates).

## Motion

- Licence: MIT License.
- Use in 0.1.0: the npm package motion is named for opted-in websites only; it is not a dependency of this repository. Reused: nothing.
- Credit: Motion, https://github.com/motiondivision/motion (Copyright (c) 2024 Motion B.V.).

## canvas-confetti

- Licence: ISC License.
- Use in 0.1.0: the npm package canvas-confetti is named in the decision tree; not a dependency. Reused: nothing.
- Credit: canvas-confetti by Kiril Vatev, https://github.com/catdad/canvas-confetti (Copyright (c) 2020, Kiril Vatev).

## @formkit/auto-animate

- Licence: MIT License.
- Use in 0.1.0: the npm package @formkit/auto-animate is named in the decision tree; not a dependency. Reused: nothing.
- Credit: AutoAnimate by FormKit, https://github.com/formkit/auto-animate (Copyright 2022 FormKit Inc.).

## dotLottie (@lottiefiles/dotlottie-web, @lottiefiles/dotlottie-react)

- Licence: MIT License.
- Use in 0.1.0: the npm packages @lottiefiles/dotlottie-web and @lottiefiles/dotlottie-react are named in the decision tree; not dependencies. Reused: nothing.
- Credit: dotLottie by LottieFiles, https://github.com/LottieFiles/dotlottie-web (Copyright (c) 2023 LottieFiles.com).

## lottie-web

- Licence: MIT License.
- Use in 0.1.0: named only to steer away from its full build and toward lottie_light. Reused: nothing.
- Credit: lottie-web by Airbnb, https://github.com/airbnb/lottie-web (Copyright (c) 2015 Bodymovin).

## FastAPI

- Licence: MIT License.
- Use in 0.1.0: the PyPI package fastapi is a test-only dependency of the milestone example; not distributed. Reused: nothing.
- Credit: FastAPI by Sebastián Ramírez, https://github.com/fastapi/fastapi (Copyright (c) 2018 Sebastián Ramírez).

## HTTPX

- Licence: BSD-3-Clause.
- Use in 0.1.0: the PyPI package httpx is a test-only dependency of the milestone example; not distributed. Reused: nothing.
- Credit: HTTPX by Encode, https://github.com/encode/httpx (Copyright © 2019, Encode OSS Ltd).

## WCAG 2.2

- Licence: W3C Document License.
- Use in 0.1.0: success criteria 2.2.2, 2.3.1 and 2.3.3 cited by number and name. Reused: nothing.
- Credit: Web Content Accessibility Guidelines (WCAG) 2.2, W3C Recommendation, https://www.w3.org/TR/WCAG22/ (Copyright © 2020-2024 World Wide Web Consortium).

## GSAP (excluded)

- Licence: proprietary, the GSAP Standard "No Charge" licence named by the npm registry entry for gsap.
- Use in 0.1.0: excluded. It is not OSI-approved and not in the decision tree; no skill names it as a step. Reused: nothing.
- Credit: GSAP, https://www.npmjs.com/package/gsap (listed so that its exclusion is on record).

## Research report (SPEC_LOCK.md)

- Terms: the maintainer's own research output, produced with Gemini Deep Research.
- Use in 0.1.0: reproduced verbatim in SPEC_LOCK.md as the build specification. The pages it cites keep their own terms; their link targets were not captured.
- Credit: shared at https://share.gemini.google/oQjtMPjZ0LZ1.

## Test-only development dependencies (not distributed)

`package.json` pins these for `scripts/tests/recipes.browser.test.mjs`. They are not part of the plugin and are never installed for its users.

| Package | Version | Licence |
| --- | --- | --- |
| @formkit/auto-animate | 0.11.0 | MIT |
| @lottiefiles/dotlottie-web | 0.83.2 | MIT |
| canvas-confetti | 1.9.4 | ISC |
| esbuild | 0.28.2 | MIT |
| motion | 15.0.3 | MIT |
| playwright-core | 1.66.0 | Apache-2.0 |
| react, react-dom | 19.3.1 | MIT |
