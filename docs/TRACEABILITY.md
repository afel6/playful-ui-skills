# Traceability matrix

Every requirement of the research report in [SPEC_LOCK.md](../SPEC_LOCK.md) and every decision in §2–§5 and §7 of the maintainer's build brief for 0.1.0 has one row here, with a fixed ID. Each row says where the requirement is implemented, how it is verified and its status. `scripts/tests/test_traceability.py` checks the matrix.

## How to read it

- **ID**: `SL-nn` for a SPEC_LOCK requirement, `BR-nn` for a decision of the build brief. IDs never change and are never reused.
- **Source**: `Lx` is line x of the SPEC_LOCK.md body (the text inside its fenced block). `§n` is a section of the maintainer's build brief, which is not published; each row restates its requirement. §2 is the maintainer's decisions (repository, licence, author, compose rather than duplicate, licence checks), §3 what to build (§3.1 zones, §3.2 pattern catalogue, §3.3 library decision tree, §3.4 guards, §3.5 FastAPI milestones, §3.6 website easter eggs, §3.7 professional microinteractions), §4 the skill and repository standard, §5 integration and §7 the quality bar.
- **Owner**: the build slice that delivers the row. 1: repository scaffold (licence, version, manifests, CI, SPEC_LOCK, sources, this matrix, routing tests). 2: the four skills and their tests. 3: README, the final state of this matrix and the whole-suite run. 4: release (repository, pull request, CI, tag, GitHub release, install from the tag). 5: the section-team roster.
- **File**: a path in this repository, or `external:` and a place outside it.
- **Anchor**: text that is present in the file once the row is done; `pending` until it is known.
- **Test**: a test file under `scripts/tests/`, or `run:` and the command, CI job or named manual check that gives the evidence.
- **Status**: `planned`, `done`, `deviation` (a maintainer decision below wins over the research; the note names the winning § and the decision) or `blocked` (the note names the blocker).

## Maintainer decisions

Where the research and the maintainer's decisions differ, the decisions win. The SPEC_LOCK body is never edited; each difference is a `deviation` row below.

- **D1** Four skills (playful-ui, professional-microinteractions, website-easter-eggs, fastapi-milestones) instead of one skill named adding-playful-ui; the shared recipes file is split across them. Wins: §3.6, §3.7.
- **D2** Plugin layout `skills/<name>/` instead of `.agents/skills/` and `.claude/skills/`. Wins: §4.
- **D3** Motion's agent skill is not installed with `npx motion-ai`, because that runs code that has not been read; Motion is named and linked only. Wins: §2.
- **D4** Frontmatter keys are exactly name, description and license, with no compatibility key; React 18/19 and FastAPI support is stated in each skill's body. Wins: §4.
- **D5** Descriptions are at most 400 characters, not under 1,024. Wins: §4.
- **D6** Lottie animations stop after 3 loops, a value inside the range of 2 to 3 the research gives. Recorded for traceability; not a deviation.
- **D7** No `/api/v1/ui/easter-egg` endpoint: milestones travel only in `meta.milestone_unlocked`, and easter eggs are client-side and opt-in. Wins: §3.5, §3.6.
- **D8** GSAP is excluded: its licence is proprietary, not OSI-approved, and it is not in the decision tree. Wins: §2, §3.3.
- **D9** Motion is used only on opted-in websites, through website-easter-eggs, not as a general step of the decision tree. Wins: §2, §3.3.
- **D10** Keyboard and Konami easter eggs run only on opted-in websites, never as power-user discovery in dashboards. Wins: §3.4.
- **D11** The decision tree has plain CSS and the View Transitions API as two steps, not one. Wins: §3.3.
- **D12** taste-skill and ui-ux-pro-max are not composed; web-design-guidelines is named only as an optional audit, because its licence is stated in its README only. Wins: §2.
- **D13** The licences of the Emil Kowalski skills and alive-web, which the research could not verify, were read at the primary source: both MIT. A fact update, not a deviation.

## Matrix

<!-- matrix:start -->
| ID | Requirement | Source | Owner | File | Anchor | Test | Status | Note |
|---|---|---|---|---|---|---|---|---|
| SL-01 | Play only on low-risk surfaces, within strict performance and accessibility budgets | L3–L4 | 2 | skills/playful-ui/SKILL.md | pending | scripts/tests/test_skills_content.py | planned |  |
| SL-02 | Compose existing skills; build only the thin layer they lack: surface boundaries, guards, FastAPI milestone conventions | L7–L8, L611 | 2 | skills/playful-ui/SKILL.md | pending | scripts/tests/test_skills_content.py | planned |  |
| SL-03 | Measured evidence kept apart from practitioner judgment: secondary-source UX figures and vendor benchmarks are labelled, never quoted as primary | L11, L18, L200, L404, L410, L479 | 2 | skills/playful-ui/SKILL.md | pending | run: skill-build-check.py per skill (SBC-03, SBC-04) | planned | A figure beside a claim word carries its source type on the same line |
| SL-04 | Hover and press feedback: 100–220 ms transform or opacity; not on every static card, no layout shift, never over 500 ms | L22–L38 | 2 | skills/professional-microinteractions/SKILL.md | pending | scripts/tests/test_skills_content.py | planned |  |
| SL-05 | Magnetic buttons only on isolated hero calls to action or marketing pages, never in dense toolbars or forms | L41–L52, L193 | 2 | skills/playful-ui/references/patterns.md | pending | scripts/tests/test_skills_content.py | planned |  |
| SL-06 | Cursor effects only on exploratory or creative sites, never hiding the native pointer in productivity apps | L55–L70 | 2 | skills/playful-ui/references/patterns.md | pending | scripts/tests/test_skills_content.py | planned |  |
| SL-07 | Confetti only for rare, earned milestones: never on routine saves, never ignoring reduced motion, never blocking clicks | L73–L89 | 2 | skills/playful-ui/references/guards.mjs | createConfettiGate | scripts/tests/guards.test.mjs | planned |  |
| SL-08 | Loading play only for real waits: never delays a ready interface, never loops past 5 s without a pause | L92–L108, L199 | 2 | skills/playful-ui/references/patterns.md | pending | scripts/tests/test_skills_content.py | planned |  |
| SL-09 | Empty-state play explains why the panel is empty, offers actions to fill it and never leaves a failed load in doubt | L111–L126, L198 | 2 | skills/playful-ui/references/patterns.md | pending | scripts/tests/test_skills_content.py | planned |  |
| SL-10 | Keyboard easter eggs never capture keystrokes in form inputs and never flash more than three times a second | L129–L145, L194–L195 | 2 | skills/playful-ui/references/guards.mjs | createKonamiListener | scripts/tests/guards.test.mjs | planned |  |
| SL-11 | Keyboard easter eggs as opt-in discovery for power users in dashboards | L135 | 2 | skills/website-easter-eggs/SKILL.md | pending | scripts/tests/test_routing.py | deviation | §3.4 wins, D10: opted-in websites only |
| SL-12 | Logo secrets stay in brand chrome, degrade gracefully when spammed, and a single click still goes home | L148–L158 | 2 | skills/website-easter-eggs/SKILL.md | pending | scripts/tests/test_skills_content.py | planned |  |
| SL-13 | Console greetings have no interface footprint, never clutter error logs and never show stack details | L161–L167 | 2 | skills/website-easter-eggs/SKILL.md | pending | scripts/tests/test_skills_content.py | planned |  |
| SL-14 | Sound is user-enabled or muted by default, with an explicit mute toggle and no overlap on rapid clicks | L170–L176, L196 | 2 | skills/playful-ui/references/patterns.md | pending | scripts/tests/test_skills_content.py | planned |  |
| SL-15 | Seasonal touches are time-boxed and non-blocking, removed after the event, never slow loads or hide controls | L179–L191 | 2 | skills/website-easter-eggs/SKILL.md | pending | scripts/tests/test_skills_content.py | planned |  |
| SL-16 | Inspiration galleries give behavioural parameters only; no copied assets or code; each repository's licence checked; unverified sources not mined | L12, L205, L271–L277 | 1 | SOURCES.md | Status: | run: manual read of the skills against the upstream texts | planned |  |
| SL-17 | Plain CSS and View Transitions are the zero-bundle baseline; a library only for exits, interruptible springs, timelines or vector playback | L281 | 2 | skills/playful-ui/SKILL.md | pending | scripts/tests/test_skills_content.py | planned |  |
| SL-18 | Motion components sit under MotionConfig reducedMotion="user" | L303, L400, L648, L658 | 2 | skills/website-easter-eggs/SKILL.md | reducedMotion="user" | scripts/tests/test_skills_content.py | planned |  |
| SL-19 | m with LazyMotion, or plain CSS, instead of the full Motion bundle on simple surfaces | L295, L401–L402 | 2 | skills/website-easter-eggs/SKILL.md | LazyMotion | scripts/tests/test_skills_content.py | planned |  |
| SL-20 | GSAP offered as free for commercial use | L306–L322, L405 | 1 | SOURCES.md | GSAP | run: npm view gsap license | deviation | §2 and §3.3 win, D8: excluded |
| SL-21 | No full lottie-web build (eval breaks a strict CSP); lottie_light where expressions are absent; dotLottie by dynamic import with self-hosted, preloaded wasm | L334, L403, L669 | 2 | skills/playful-ui/SKILL.md | @lottiefiles/dotlottie-web | scripts/tests/test_skills_content.py | planned |  |
| SL-22 | Lottie loops pause after 2–3 loops or freeze on a static frame | L342, L469, L650, L661 | 2 | skills/playful-ui/references/guards.mjs | lottieController | scripts/tests/guards.test.mjs | planned | D6: stops after 3 loops, inside the range |
| SL-23 | canvas-confetti is imported dynamically and called with disableForReducedMotion: true | L364, L649, L659 | 2 | skills/playful-ui/references/guards.mjs | disableForReducedMotion: true | scripts/tests/guards.test.mjs | planned |  |
| SL-24 | @formkit/auto-animate for lists whose children are added, removed or reordered, relying on its automatic reduced-motion handling | L380–L398, L660 | 2 | skills/playful-ui/SKILL.md | @formkit/auto-animate | scripts/tests/test_skills_content.py | planned |  |
| SL-25 | No elaborate screen-entry animations in dashboards | L4, L410 | 2 | skills/professional-microinteractions/SKILL.md | pending | scripts/tests/test_skills_content.py | planned |  |
| SL-26 | Zone: empty states and 404 pages are safe, with a clear status and setup links | L415 | 2 | skills/playful-ui/SKILL.md | pending | scripts/tests/test_skills_content.py | planned |  |
| SL-27 | Zone: success and milestones are safe when earned, without interrupting routine edits | L421 | 2 | skills/playful-ui/SKILL.md | pending | scripts/tests/test_skills_content.py | planned |  |
| SL-28 | Zone: onboarding and about pages are safe under 2 s and skippable | L426 | 2 | skills/playful-ui/SKILL.md | pending | scripts/tests/test_skills_content.py | planned |  |
| SL-29 | Zone: control feedback is safe at 100–200 ms through transform and opacity | L431 | 2 | skills/professional-microinteractions/SKILL.md | pending | scripts/tests/test_skills_content.py | planned |  |
| SL-30 | Zone: dense data tables and grids are forbidden | L411, L436 | 2 | skills/playful-ui/SKILL.md | pending | scripts/tests/test_routing.py | planned |  |
| SL-31 | Zone: error states get no play; at most a brief shake of about 300 ms with clear recovery copy | L441 | 2 | skills/professional-microinteractions/SKILL.md | pending | scripts/tests/test_routing.py | planned |  |
| SL-32 | Zone: destructive actions get no play; sober confirmation and a clear undo | L446 | 2 | skills/playful-ui/SKILL.md | pending | scripts/tests/test_routing.py | planned |  |
| SL-33 | Zone: ambient background loops are avoided | L451 | 2 | skills/playful-ui/SKILL.md | pending | scripts/tests/test_skills_content.py | planned |  |
| SL-34 | Animate transform and opacity only; never width, height, top, left, margin or transition: all | L455, L667 | 2 | skills/playful-ui/references/patterns.md | pending | scripts/tests/test_skills_content.py | planned |  |
| SL-35 | A frame budget of about 16.7 ms at 60 fps, and INP at or below 200 ms | L456–L457, L670 | 2 | skills/playful-ui/references/patterns.md | INP | scripts/tests/test_skills_content.py | planned |  |
| SL-36 | Heavy celebration modules load by dynamic import() only when triggered | L458–L459, L668 | 2 | skills/playful-ui/references/patterns.md | import( | scripts/tests/test_skills_content.py | planned |  |
| SL-37 | Motion budget per screen: one hero motion, two or three supporting transitions, unlimited fast control feedback | L460 | 2 | skills/playful-ui/SKILL.md | pending | scripts/tests/test_skills_content.py | planned |  |
| SL-38 | WCAG 2.2.2: automatic motion over 5 s can be paused, stopped or hidden, or stops after 2–3 cycles | L467–L469, L664 | 2 | skills/playful-ui/references/guards.mjs | maxBurstMs | scripts/tests/guards.test.mjs | planned |  |
| SL-39 | WCAG 2.3.1: no effect flashes more than three times a second | L472–L474, L664 | 2 | skills/playful-ui/references/patterns.md | 2.3.1 | scripts/tests/test_skills_content.py | planned |  |
| SL-40 | WCAG 2.3.3: motion triggered by interaction respects prefers-reduced-motion | L477–L479 | 2 | skills/playful-ui/references/guards.mjs | prefersReducedMotion | scripts/tests/guards.test.mjs | planned |  |
| SL-41 | Under reduced motion, movement becomes an instant change or an opacity fade | L481, L660 | 2 | skills/playful-ui/references/patterns.md | pending | scripts/tests/test_skills_content.py | planned |  |
| SL-42 | Never motion or sound alone: every animated outcome also has visible text, an icon or an ARIA announcement | L482, L673 | 2 | skills/playful-ui/references/patterns.md | pending | scripts/tests/test_skills_content.py | planned |  |
| SL-43 | Modal close buttons are never overlapped or delayed by entrance animations | L483, L673 | 2 | skills/playful-ui/references/patterns.md | pending | scripts/tests/test_skills_content.py | planned |  |
| SL-44 | Global keydown listeners ignore input, textarea, select and contenteditable targets and held modifier keys | L484, L651, L673 | 2 | skills/playful-ui/references/guards.mjs | createKonamiListener | scripts/tests/guards.test.mjs | planned |  |
| SL-45 | Video-rendering skills are out of scope | L488–L491 | 3 | README.md | pending | run: manual read of README.md | planned |  |
| SL-46 | alive-web licence unverified in the research | L494–L502 | 1 | SOURCES.md | danielyerushalmi/alive-web | run: gh api repos/danielyerushalmi/alive-web/license | planned | D13: read at the primary source, MIT |
| SL-47 | Emil Kowalski skills: licence checked before relying on them | L537–L547, L610 | 1 | SOURCES.md | emilkowalski/skills | run: gh api repos/emilkowalski/skills/license | planned | D13: read at the primary source, MIT |
| SL-48 | Compose impeccable (/delight, /animate, /onboard, /audit) | L520–L534, L608–L609 | 2 | skills/playful-ui/SKILL.md | /delight | scripts/tests/test_skills_content.py | planned |  |
| SL-49 | Compose frontend-design and the Emil Kowalski skills as the pure-Markdown option | L503–L518, L610 | 2 | skills/playful-ui/SKILL.md | frontend-design | scripts/tests/test_skills_content.py | planned |  |
| SL-50 | Install Motion's /motion skill with npx motion-ai | L550–L562, L609 | 2 | skills/website-easter-eggs/SKILL.md | pending | scripts/tests/test_skills_content.py | deviation | §2 wins, D3: named and linked only |
| SL-51 | Install web-design-guidelines alongside for audit coverage | L589–L597, L609 | 2 | skills/playful-ui/SKILL.md | pending | scripts/tests/test_skills_content.py | deviation | §2 wins, D12: optional audit only |
| SL-52 | taste-skill and ui-ux-pro-max as available packs | L563–L588 | 1 | SOURCES.md | pending | run: manual read of SOURCES.md | deviation | §2 wins, D12: not composed |
| SL-53 | The skills follow the agentskills.io specification | L615 | 2 | skills/playful-ui/skill.yaml | pending | run: skill-build-check.py per skill (SBC-01) | planned |  |
| SL-54 | One skill named adding-playful-ui | L615, L626 | 2 | skills/playful-ui/SKILL.md | pending | scripts/tests/test_repo.py | deviation | §3.6 and §3.7 win, D1: four skills |
| SL-55 | Canonical copy in .agents/skills/ and .claude/skills/ | L615 | 1 | .claude-plugin/plugin.json | pending | run: claude plugin validate . --strict | deviation | §4 wins, D2: skills/<name>/ |
| SL-56 | No allowed-tools wildcards | L615 | 2 | skills/playful-ui/SKILL.md | pending | scripts/tests/test_repo.py | planned |  |
| SL-57 | Three-tier progressive disclosure: frontmatter, SKILL.md body, references on demand | L616–L645 | 2 | skills/playful-ui/SKILL.md | pending | scripts/tests/test_repo.py | planned |  |
| SL-58 | Name of 1–64 characters, lowercase letters and hyphens, without "claude" or "anthropic" | L626 | 2 | skills/playful-ui/skill.yaml | pending | run: skill-build-check.py per skill (SBC-01) | planned |  |
| SL-59 | Description in the third person, says what and when, no XML | L627 | 2 | skills/playful-ui/SKILL.md | pending | scripts/tests/test_repo.py | planned |  |
| SL-60 | Description under 1,024 characters | L627 | 2 | skills/playful-ui/SKILL.md | pending | scripts/tests/test_repo.py | deviation | §4 wins, D5: at most 400 characters |
| SL-61 | Frontmatter license: MIT | L628 | 2 | skills/playful-ui/SKILL.md | license: MIT | scripts/tests/test_repo.py | planned |  |
| SL-62 | Frontmatter compatibility key for React 18/19 and FastAPI | L628 | 2 | skills/playful-ui/SKILL.md | pending | scripts/tests/test_repo.py | deviation | §4 wins, D4: support stated in the body |
| SL-63 | SKILL.md body under the recommended 5,000 tokens | L633 | 2 | skills/playful-ui/SKILL.md | pending | scripts/tests/test_repo.py | planned | Checked as at most 20,000 characters |
| SL-64 | SKILL.md holds the pattern names, zone matrix, decision tree, milestone contract and checklist; copy-paste snippets live in references/ | L635, L647 | 2 | skills/playful-ui/SKILL.md | pending | scripts/tests/test_skills_content.py | planned |  |
| SL-65 | Decision tree with CSS and View Transitions as a single step | L635 | 2 | skills/playful-ui/SKILL.md | pending | scripts/tests/test_skills_content.py | deviation | §3.3 wins, D11: two steps |
| SL-66 | Motion with LazyMotion as a general step of the decision tree | L635, L648 | 2 | skills/website-easter-eggs/SKILL.md | pending | scripts/tests/test_skills_content.py | deviation | §2 and §3.3 win, D9: opted-in websites only |
| SL-67 | References one level deep; a reference over 100 lines starts with a table of contents | L636–L640 | 2 | skills/playful-ui/references/patterns.md | pending | scripts/tests/test_repo.py | planned |  |
| SL-68 | One shared references/react-fastapi-recipes.md | L641–L645 | 2 | skills/fastapi-milestones/references/fastapi-example.md | pending | scripts/tests/test_repo.py | deviation | §3.6 and §3.7 win, D1: recipes split across the four skills |
| SL-69 | FastAPI sends an optional, non-breaking meta.milestone_unlocked hint; no core schema change, no added latency | L651 | 2 | skills/fastapi-milestones/SKILL.md | meta.milestone_unlocked | scripts/tests/test_fastapi_example.py | planned |  |
| SL-70 | A dedicated /api/v1/ui/easter-egg endpoint | L651 | 2 | skills/fastapi-milestones/SKILL.md | pending | scripts/tests/test_fastapi_example.py | deviation | §3.5 and §3.6 win, D7: meta.milestone_unlocked only |
| SL-71 | A verification checklist is passed before any task under the skill is finished | L653 | 2 | skills/playful-ui/SKILL.md | pending | scripts/tests/test_skills_content.py | planned |  |
| SL-72 | Checklist: zone and trust check | L655 | 2 | skills/playful-ui/SKILL.md | pending | scripts/tests/test_skills_content.py | planned |  |
| SL-73 | Checklist: reduced-motion check | L658–L662 | 2 | skills/playful-ui/SKILL.md | pending | scripts/tests/test_skills_content.py | planned |  |
| SL-74 | Checklist: WCAG 2.2 flash and autoplay check | L664 | 2 | skills/playful-ui/SKILL.md | pending | scripts/tests/test_skills_content.py | planned |  |
| SL-75 | Checklist: performance and bundle check | L667–L671 | 2 | skills/playful-ui/SKILL.md | pending | scripts/tests/test_skills_content.py | planned |  |
| SL-76 | Checklist: keyboard and screen-reader check | L673 | 2 | skills/playful-ui/SKILL.md | pending | scripts/tests/test_skills_content.py | planned |  |
| SL-77 | Checklist: audit and visual check at desktop and mobile widths, with web-design-guidelines or the impeccable audit if installed | L676 | 2 | skills/playful-ui/SKILL.md | pending | scripts/tests/test_skills_content.py | planned |  |
| BR-01 | A separate public GitHub repository, afel6/playful-ui-skills | §2 | 4 | README.md | afel6/playful-ui-skills | run: gh repo view afel6/playful-ui-skills | planned |  |
| BR-02 | Licence MIT | §2 | 1 | LICENSE | MIT License | scripts/tests/test_repo.py | planned |  |
| BR-03 | Author Abdalraouf Alkabir in the README and the plugin metadata | §2 | 1 | .claude-plugin/plugin.json | Abdalraouf Alkabir | scripts/tests/test_repo.py | planned | The README follows in slice 3 |
| BR-04 | Compose, do not duplicate: only the missing thin layer is built | §2 | 2 | skills/playful-ui/SKILL.md | pending | scripts/tests/test_skills_content.py | planned |  |
| BR-05 | impeccable (Apache-2.0) is referenced by name; its licence, NOTICE and attribution are kept for anything reused | §2 | 1 | THIRD_PARTY_NOTICES.md | pbakaus/impeccable | run: gh api repos/pbakaus/impeccable/license | planned |  |
| BR-06 | The exact Emil Kowalski skill source and its licence are identified before relying on it | §2 | 1 | SOURCES.md | emilkowalski/skills | run: gh api repos/emilkowalski/skills/license | planned |  |
| BR-07 | Motion only for opted-in websites, through LazyMotion, never a default dependency | §2 | 2 | skills/website-easter-eggs/SKILL.md | LazyMotion | scripts/tests/test_skills_content.py | planned |  |
| BR-08 | alive-web (MIT): copyright and licence notice kept for anything reused | §2 | 1 | THIRD_PARTY_NOTICES.md | alive-web | run: gh api repos/afel6/section-team/license | planned |  |
| BR-09 | What is installed, and every upstream licence, verified at the primary source | §2 | 1 | SOURCES.md | Status: verified | run: gh api repos/<owner>/<repo>/license and npm view <package> license | planned |  |
| BR-10 | Missing pieces installed only if licence-safe for a public MIT repository | §2 | 2 | scripts/tests/requirements.txt | fastapi | run: pip install -r scripts/tests/requirements.txt (CI job tests) | planned | Test-only packages; each licence is in SOURCES.md |
| BR-11 | Every upstream credited in the README | §2 | 3 | README.md | pending | scripts/tests/test_notices.py | planned |  |
| BR-12 | Every upstream credited in a notices file | §2 | 1 | THIRD_PARTY_NOTICES.md | pending | scripts/tests/test_notices.py | planned |  |
| BR-13 | Nothing licence-incompatible is copied; where copying is not clearly permitted, compose by name and write original guidance | §2 | 2 | skills/playful-ui/SKILL.md | pending | run: manual read of the skills against the upstream texts | planned |  |
| BR-14 | An ambiguous licence stops that item and is reported, never guessed | §2 | 1 | SOURCES.md | vercel-labs/agent-skills | run: gh api repos/vercel-labs/agent-skills/license | planned | web-design-guidelines: licence stated in its README only; named as an optional audit (D12) |
| BR-15 | Safe and forbidden zones; professional by default, play opt-in | §3.1 | 2 | skills/playful-ui/SKILL.md | pending | scripts/tests/test_routing.py | planned |  |
| BR-16 | Pattern catalogue: named patterns, each with when to use, when not, a sketch, accessibility and performance notes | §3.2 | 2 | skills/playful-ui/references/patterns.md | pending | scripts/tests/test_skills_content.py | planned |  |
| BR-17 | Decision tree: CSS, View Transitions, auto-animate, Motion LazyMotion on opted-in websites, canvas-confetti, dotLottie; a rule for each step up | §3.3 | 2 | skills/playful-ui/SKILL.md | pending | scripts/tests/test_skills_content.py | planned |  |
| BR-18 | prefers-reduced-motion honoured everywhere | §3.4 | 2 | skills/playful-ui/references/guards.mjs | prefersReducedMotion | scripts/tests/guards.test.mjs | planned |  |
| BR-19 | Confetti only for genuine milestones or opt-in; never blocking, rate-limited and dismissible | §3.4 | 2 | skills/playful-ui/references/guards.mjs | createConfettiGate | scripts/tests/guards.test.mjs | planned |  |
| BR-20 | Lottie paused or replaced under reduced motion and off-screen, with a static fallback | §3.4 | 2 | skills/playful-ui/references/guards.mjs | lottieController | scripts/tests/guards.test.mjs | planned |  |
| BR-21 | Konami triggers only on opted-in websites, never interfering with inputs, keyboard navigation, screen readers or shortcuts | §3.4 | 2 | skills/playful-ui/references/guards.mjs | createKonamiListener | scripts/tests/guards.test.mjs | planned |  |
| BR-22 | Milestone contract: the event shape | §3.5 | 2 | skills/fastapi-milestones/SKILL.md | meta.milestone_unlocked | scripts/tests/test_milestone_check.py | planned |  |
| BR-23 | Milestone contract: idempotency and de-duplication | §3.5 | 2 | skills/fastapi-milestones/references/fastapi-example.md | dedupe_key | scripts/tests/test_fastapi_example.py | planned |  |
| BR-24 | Milestone contract: no personal data in the payload | §3.5 | 2 | skills/fastapi-milestones/scripts/milestone_check.py | pending | scripts/tests/test_milestone_check.py | planned |  |
| BR-25 | Milestone contract: client-side guard checks before celebrating | §3.5 | 2 | skills/playful-ui/references/guards.mjs | shouldCelebrate | scripts/tests/guards.test.mjs | planned |  |
| BR-26 | Milestone contract: example code | §3.5 | 2 | skills/fastapi-milestones/references/fastapi-example.md | pending | scripts/tests/test_fastapi_example.py | planned |  |
| BR-27 | Website easter eggs as a separate, opt-in skill | §3.6 | 2 | skills/website-easter-eggs/SKILL.md | pending | scripts/tests/test_routing.py | planned |  |
| BR-28 | Professional microinteractions as a separate skill: subtle, task-serving feedback with its own safe and forbidden rules | §3.7 | 2 | skills/professional-microinteractions/SKILL.md | pending | scripts/tests/test_routing.py | planned |  |
| BR-29 | Valid frontmatter; description at most 400 characters and the same in skill.yaml | §4 | 2 | skills/playful-ui/skill.yaml | description | scripts/tests/test_repo.py | planned |  |
| BR-30 | A skill.yaml for each skill | §4 | 2 | skills/fastapi-milestones/skill.yaml | include_in_prompt | scripts/tests/test_repo.py | planned |  |
| BR-31 | Installable layout matching the afel6 plugin convention | §4 | 1 | .claude-plugin/plugin.json | pending | run: claude plugin validate . --strict | planned |  |
| BR-32 | README: author, what it is and is not, safe and forbidden summary, install, usage, credits and notices | §4 | 3 | README.md | pending | scripts/tests/test_notices.py | planned |  |
| BR-33 | SPEC_LOCK.md, verbatim, with source URL and retrieval date | §4 | 1 | SPEC_LOCK.md | SPEC_LOCK BODY START | scripts/tests/test_spec_lock.py | planned |  |
| BR-34 | Changelog and version | §4 | 1 | CHANGELOG.md | 0.1.0 | scripts/tests/test_repo.py | planned |  |
| BR-35 | Contribution and licence notes as the convention has them | §4 | 3 | README.md | pending | scripts/tests/test_notices.py | planned |  |
| BR-36 | CI on Windows, plus Ubuntu and macOS | §4 | 1 | .github/workflows/ci.yml | windows-latest | scripts/tests/test_repo.py | planned |  |
| BR-37 | Tests: frontmatter, the 400-character limit and skill.yaml validation | §4 | 1 | scripts/tests/test_repo.py | skill.yaml | scripts/tests/test_repo.py | planned |  |
| BR-38 | Tests: installable-path checks | §4 | 1 | scripts/tests/test_repo.py | pending | scripts/tests/test_repo.py | planned |  |
| BR-39 | Tests: licence and credit presence checks | §4 | 3 | scripts/tests/test_notices.py | pending | scripts/tests/test_notices.py | planned |  |
| BR-40 | Tests: guard self-tests for reduced motion, confetti gating, Lottie fallback and Konami opt-in | §4 | 2 | scripts/tests/guards.test.mjs | pending | scripts/tests/guards.test.mjs | planned |  |
| BR-41 | Tests: library decision and pattern consistency checks | §4 | 2 | scripts/tests/test_skills_content.py | pending | scripts/tests/test_skills_content.py | planned |  |
| BR-42 | Tests: the FastAPI milestone example is exercised by a test | §4 | 2 | scripts/tests/test_fastapi_example.py | pending | scripts/tests/test_fastapi_example.py | planned |  |
| BR-43 | Tests actually run in CI, not merely exist | §4 | 1 | .github/workflows/ci.yml | unittest discover | scripts/tests/test_repo.py | planned |  |
| BR-44 | Installed from the published tag; claude plugin list shows it once, enabled, without errors; a real load check | §5 | 4 | README.md | #v0.1.0 | run: claude plugin list | planned |  |
| BR-45 | Listed in the section-team roster for its frontend agent; roster reapplied; the agent file picks it up | §5 | 5 | external: afel6/section-team roster | playful-ui-skills: | run: section-team roster CI and the reapplied agent file | planned |  |
| BR-46 | Routing tests: positive and negative prompts; they say plainly that they match description words and run no model | §5 | 1 | scripts/tests/test_routing.py | pending | scripts/tests/test_routing.py | planned |  |
| BR-47 | Original thin-layer writing; no copied incompatible text or code | §7 | 2 | skills/playful-ui/SKILL.md | pending | run: manual read of the skills against the upstream texts | planned |  |
| BR-48 | No placeholder or TODO content passed off as finished | §7 | 3 | docs/TRACEABILITY.md | pending | scripts/tests/test_traceability.py | planned | Slice 3 adds the check that no row is still planned |
| BR-49 | Examples run | §7 | 2 | skills/fastapi-milestones/references/fastapi-example.md | pending | scripts/tests/test_fastapi_example.py | planned | The guard snippets run in scripts/tests/guards.test.mjs |
| BR-50 | Accessibility in every pattern: reduced motion, focus, screen readers | §7 | 2 | skills/playful-ui/references/patterns.md | pending | scripts/tests/test_skills_content.py | planned |  |
| BR-51 | Performance in every pattern: bundle weight, no layout thrash, paused off-screen | §7 | 2 | skills/playful-ui/references/patterns.md | pending | scripts/tests/test_skills_content.py | planned |  |
| BR-52 | Professional and playful parts kept cleanly apart | §7 | 2 | skills/professional-microinteractions/SKILL.md | pending | scripts/tests/test_routing.py | planned |  |
<!-- matrix:end -->
