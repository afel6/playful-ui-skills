# SPEC_LOCK: playful UI micro-interactions and easter eggs

This file holds, verbatim, the research report that playful-ui-skills 0.1.0 is built against.

- Public source: https://share.gemini.google/oQjtMPjZ0LZ1
- Resolved URL: https://gemini.google.com/share/a6deb07f70334faadb4d3c3ce40943d7
- Retrieved: 2026-12-15
- Method: the innerText of the shared Deep Research response element, captured with headless Microsoft Edge over the DevTools protocol. The sha256 of that text with every whitespace character removed, e7c557f6126f5319a13894f87672a0a85454a9100c57cc5e97cd81cd52872fe0, matched the page as viewed in a normal browser, whose copy differed only by non-breaking-space padding around the citation chips. The link targets of the citation chips were not captured.
- Body sha256: 240e956912b332ae3690ee4eac689c1a6cb448242edf1746135b27ef8dad1c49 (the UTF-8 bytes of the body below, from the first character after the opening fence line to the last character before the closing fence line; LF line ends, no final newline).
- Line numbers: Lx in docs/TRACEABILITY.md means line x of the body.

## Rule

The body is verbatim and is never edited: not re-wrapped, re-encoded, trimmed or corrected. Where it conflicts with the maintainer's decisions, the decisions win, and docs/TRACEABILITY.md records each conflict as a deviation row; the body stays as captured.

<!-- SPEC_LOCK BODY START -->
```text
Playful UI Micro-Interactions and Easter Eggs for React and FastAPI Dashboards

Playful micro-interactions and easter eggs can improve perceived responsiveness, clarify system state, and build product affinity in React and FastAPI applications when bounded to low-risk surfaces and strict performance and accessibility budgets
. Across professional tools and dashboards, usability research and design-engineering consensus align on a clear boundary: sub-200ms compositor-only feedback, informative empty states, milestone celebrations, and opt-in easter eggs (such as logo secrets, Konami sequences, or browser console greetings) delight users, whereas unrequested motion in data tables, error alerts, destructive confirmations, or initial screen-entry sequences erodes trust and slows work
.

Because no single off-the-shelf agent skill covers playful React and FastAPI easter eggs end to end, installing and composing existing skills beats building a full skill from scratch. Pairing Paul Bakaus's Apache-2.0 impeccable (which provides /delight, /animate, /onboard, and /audit commands) or Anthropic's Apache-2.0 frontend-design with emilkowalski/skills, Motion's MIT /motion skill (npx motion-ai), and Vercel's web-design-guidelines covers visual direction, motion physics, current API usage, and accessibility auditing
. You then only need a lightweight custom skill following the agentskills.io specification to encode your dashboard safety zones, React library defaults, and FastAPI milestone-trigger conventions
.

Two evidence caveats apply throughout this report. First, while WCAG 2.2 requirements, package licenses, and measured bundle figures come from standards documentation, package registries, and engineering benchmarks, several widely cited UX statistics—such as Booking.com's 22% faster time-to-interaction, Carnegie Mellon's 18% satisfaction lift, and Nielsen Norman Group (NN/G) wait-screen percentages—appear only in secondary blog summaries in the available sources rather than primary empirical papers
. Second, repository contents for danielyerushalmi/alive-web and entries for UI Movement were unavailable in the retrieved sources and are flagged explicitly where gaps exist
.

Playful Micro-Interaction and Easter-Egg Pattern Catalogue

NN/G defines a micro-interaction as a single-purpose trigger-and-feedback pair that conveys system status, prevents errors, or expresses brand personality
. Separating measured evidence from practitioner judgment is important across these 11 patterns: empirical usability literature supports feedback and progress indicators that clarify state and reduce wait anxiety, whereas the tone and placement of purely whimsical touches rest largely on practitioner experience
.

Pattern	What It Is	When It Delights	When It Annoys	Documented Examples
Hover and press feedback	

100–220ms transform or opacity shifts, fills, or hold-to-trigger states

	

Clarifies interactive affordance and gives instant click confirmation

	

Applied to every static card, shifts layout, or runs >500ms

	

Instagram Super Like
, Twitter Retweet
, Codrops Gooey Text


Magnetic buttons	

Button shifts subtly toward approaching pointer and settles on leave

	

Isolated hero CTAs or marketing pages with ample whitespace

	Dense toolbars or forms where moving hit targets hurt pointer precision	

21st.dev/@bundui Magnetic Button
; Contra showcase


Cursor effects	

Custom pointers, trailing particles, or interactive lens/magnifier overlays

	

Exploratory media, inspection widgets, or creative micro-sites

	

Productivity apps where custom cursors obscure native pointers or distract

	

Preview interactive magnifier
, Awwwards 5 Years element


Confetti and celebrations	

On-demand canvas particle bursts, fireworks, or unlocked-badge effects

	

Rare, earned milestones (setup finished, perfect audit score)

	

Fires on routine saves, ignores reduced motion, or blocks clicks

	

Chrome Lighthouse fireworks
, mymind achievement
, Opal gems


Skeleton and loading play	

Layout-matched skeletons, witty status cues, or animated pull-to-refresh

	

Real async waits where transparent progress reduces abandonment

	

Artificially delays ready UIs (>2s) or loops past 5s without pause

	

Claude and Reddit pull-to-refresh
, Slack sending indicator
, Things


Empty-state play	

Interactive graphics, playable 404 widgets, or mini-demos in zero-data panels

	

Explains why a panel is empty and offers direct actions to populate it

	

Leaves users guessing whether data failed to load or filters matched nothing

	

Basedash empty states
, Apple Music 404 iPod


Keyboard easter eggs	

Hidden keydown sequence (e.g., Konami code) or keyword unlocks a mode

	

Opt-in discovery by power users with zero baseline visual clutter

	

Captures keystrokes inside form inputs or flashes >3 times/sec

	

YouTube "awesome" rainbow bar
, Bank of Canada
, Simo Ahava


Logo-click and hover secrets	

Tapping, clicking, or hovering on the brand mark cycles icons or reveals credits

	

Isolated to brand chrome and disables gracefully if spammed

	Single click breaks the expected "navigate to dashboard home" action	

Ghostty icon cycle, Hand Mirror developer card, Dub.co & Vercel logos


Terminal and console jokes	

DevTools console.log greetings, ASCII art, or interactive console prompts

	Zero UI footprint; rewards engineers inspecting network or DOM output	Clutters real production error logs or leaks internal stack details	

DevTools "Would you like to play a game?" prompt


Sound toggles	

Subtle audio chimes for confirmations/errors paired with an explicit mute toggle

	Strictly user-enabled or muted by default in focused flows	Autoplays unmuted in shared spaces or overlaps on rapid clicks	

General confirmation/error audio patterns cited in UX guides


Seasonal touches	

Time-boxed holiday logo twists, event dashboards, or mini arcade games

	

Ephemeral, non-blocking, and neatly scoped to seasonal events

	Remains live after the holiday, slows loads, or obscures main controls	

Shopify BFCM 2026 skateboarding
, Figma April Fun Week
, Resend BFCM

Three patterns carry implementation nuances in React SaaS dashboards. First, no named production SaaS dashboard example of magnetic buttons appeared in the retrieved sources beyond component libraries (21st.dev) and design showcases (Contra), reinforcing practitioner judgment that magnetic pull fits isolated focal buttons rather than dense action toolbars
. Second, keyboard easter eggs like YouTube's "awesome" scrubber effect (which turns the progress bar into a flashing rainbow) can approach WCAG 2.3.1 flash limits if animated too rapidly
, and global keydown listeners will disrupt typing unless form controls are explicitly ignored. Third, while UX articles note confirmation audio as a micro-interaction category
, no documented SaaS dashboard sound-toggle case study appeared in the available sources; making audio opt-in and muted by default is a conservative practitioner safeguard.

By contrast, empty states and loading play rest on stronger usability evidence. NN/G's observational guidance on complex applications warns that uninformative empty panels make users doubt whether a query failed, is still running, or matched zero rows; playful graphics such as Basedash's interactive empty states work only when paired with Power BI- or Loggly-style explanations and setup actions
. On wait states, primary NN/G guidance confirms progress indicators sustain engagement
, while a secondary Muzli summary attributes figures of 27% lower wait anxiety and 34% shorter perceived wait time to NN/G studies of progress indicators versus static screens
.

Inspiration Sources and Code Licensing

Mining external galleries for an agent skill requires distinguishing visual showcase directories—whose recordings depict proprietary third-party products—from open-source repositories whose code can be legally adapted into React components.

Source	Best Used For	Content Scope	Code and Asset License
Design Spells	Playful details and easter-egg ideas	

350+ tagged product recordings (Easter Egg, 404, Confetti, Skeuomorphic)

	Showcase gallery only; no reusable code license stated
Codrops	Creative web experiments and tutorials	

Downloadable SVG filter, WebGL, GSAP, and menu transition demos

	

MIT for recent demos/repos
; older templates ban "as-is" resale and mix GPL/CC BY-NC scripts


Uiverse	Copy-paste CSS micro-UI components	

Community HTML/CSS/Tailwind buttons, knobs, loaders, and toggles

	

MIT across all site UI elements


60fps.design	High-framerate motion timing study	

550–2,150+ app clips across directories, storyboards, glossaries (freemium; $75 Pro)

	

Inspiration/research reference only; no open code license stated


Hover States	Experimental web interaction curation	

Curated directory of alternative websites published by Official Business

	Outbound showcase gallery; no reusable code license stated
regards.design	Meta-discovery of design galleries	

Curated index linking to 60fps.design, Hover States, and others

	Directory only; no reusable code license stated
Ripplix	Motion timing rules and playbooks	

Categorized UI motion videos plus timing and WCAG reference guides

	Educational guide and gallery; no open code license stated
LottieFiles	Vector animations and state machines	

.json and compressed .lottie files, Lottie Creator, SDKs

	

MIT for dotLottie spec and official SDKs
; individual asset licenses unverified in reviewed sources


Awwwards Elements	Isolated award-site micro-moments	

Short clips tagged by cursor, easter egg, Konami code, and transitions

	Showcase gallery of third-party sites; no open code license stated
UI Movement	Not verified in available sources	No retrieved data on current status, scope, or catalogued patterns	Cannot verify; inspect site terms before use

In practice, only Codrops, Uiverse, and LottieFiles (for its format specification and official SDKs) provide explicit open-source licensing in the reviewed documentation, and each requires due diligence
. Uiverse's MIT license permits free commercial adaptation of CSS toggles, loaders, and knobs, though as with any unvetted community snippet, you should audit accessibility (such as prefers-reduced-motion and keyboard focus rings) before shipping
. Codrops repositories such as Theodore and GooeyTextHoverEffect use the MIT license, while older downloadable templates restrict "as-is" redistribution and include GPL or CC BY-NC third-party dependencies, making per-repository LICENSE checks mandatory
. Visual galleries like Design Spells and 60fps.design are safe to mine for behavioral parameters—durations, triggers, and easing curves—rather than copied assets
. Because UI Movement could not be verified in the available sources, exclude it from automated mining until its current terms are checked directly.

Animation Library Comparison for React Apps

Modern React animation engineering treats native CSS (@starting-style, linear() spring curves, independent transforms) and Next.js 15 / React 19 ViewTransition as the zero-bundle baseline for hover states, simple reveals, and route switches, reserving JavaScript libraries for unmount exits, interruptible spring physics, complex timelines, or vector playback
.

Library	Current Status	License	Measured / Reported Bundle Cost	Best Fit in React Apps	Reduced-Motion Support
Motion (motion/react)	

Active; formerly Framer Motion (rebranded Nov 2024; v13.5–v15.0.1 in late 2026; React 18/19 peers)

	

MIT

	

~33–34 kB full motion (50.5 kB esbuild upper bound); ~4.6–5 kB m + LazyMotion; 3.12 kB vendor min vs. 3.5 kB esbuild useAnimate mini

	

AnimatePresence unmount exits, layoutId shared elements, drag/gestures, interruptible springs

	

Defaults to "never"; must set <MotionConfig reducedMotion="user"> or use useReducedMotion()


GSAP (gsap + @gsap/react)	

Active; Webflow-owned; 100% free incl. SplitText & MorphSVG since Apr 2025 (v3.13+)

	

Standard "No Charge" License (proprietary freeware; bans Webflow-competing visual builders)

	

27.29 kB smallest core bundle (per Motion's vendor comparison; plugin sizes unverified)

	

Multi-step timelines, label navigation, MorphSVG/DrawSVG, SplitText, complex scroll choreography

	Explicit media-query handling required (specific GSAP API not detailed in reviewed sources)
Lottie (dotlottie-react / lottie-web)	

Active split: legacy JSON (lottie-web v5.13.0) vs. ThorVG WASM @lottiefiles/dotlottie-react (v0.22+)

	

MIT for dotLottie spec & official SDKs
; lottie-web license unverified in reviewed sources

	

lottie.min.js ~306 KB min (uses eval); lottie_light ~168 KB min; DotLottie JS 12.6 kB gzip + ~150 KB WASM (per vendor)

	

Bespoke >2s vector illustrations, interactive state machines, onboarding/empty states (lazy-loaded)

	

Autoplay loops violate WCAG 2.2.2/2.3.3 unless explicitly paused or frozen on a static frame


canvas-confetti	

Active, mature (v1.9.4; ~8–9.8M weekly downloads; react-canvas-confetti wrapper available)

	

ISC (canvas-confetti)
; MIT (react-canvas-confetti)

	

~15 kB est. footprint (adimverse-react-canvas-confetti 4.8 kB gzip on Bundlephobia)

	

Dynamically imported celebration bursts with custom shapes/emoji on earned milestones

	

Defaults to false; must pass disableForReducedMotion: true


@react-spring/web	

Active (v10.1.2 stable, v11.0.0-beta.1; 1.48M weekly downloads)

	

MIT

	Exact KB bundle size not reported in reviewed sources	

Physics-first springs and cross-target apps sharing react-three-fiber or react-konva

	Reduced-motion API not documented in reviewed sources; verify before shipping
@formkit/auto-animate	

Active (v0.10.2–0.11.0; 12K–14K stars; zero-config useAutoAnimate() hook)

	

MIT

	

74 KB package install size (exact minified+gzipped transfer size not reported)

	

Drop-in CRUD lists, accordions, and toast stacks where immediate children add/remove/reorder

	

Automatic: disables animations automatically when prefers-reduced-motion: reduce is active

Three implementation pitfalls should be encoded directly into any React agent skill. First, Motion silently ignores OS reduced-motion preferences by default (reducedMotion="never"), requiring <MotionConfig reducedMotion="user"> at the app root
; similarly, removing unused Framer Motion from a marketing page saved 40 KB over the wire (124 KB decoded) in one published 12-run measurement
, underscoring why m + LazyMotion or plain CSS should be preferred on simple surfaces
. Second, lottie-web evaluates After Effects expressions with eval in its default 306 KB build, causing Vite warnings and strict Content Security Policy (CSP) failures; using lottie_light (~168 KB, no expressions) or dynamically importing @lottiefiles/dotlottie-react with a self-hosted, preloaded .wasm decoder avoids CSP errors and protects Largest Contentful Paint (LCP)
. Vendor claims from LottieFiles that .lottie files are 2–10x smaller than Lottie JSON and run at 120+ FPS should be treated as vendor benchmarks until measured on your own assets
. Third, GSAP's May 2025 Standard License makes every former Club GSAP plugin free for commercial SaaS and AI-generated code, but it remains proprietary freeware that forbids building visual animation tools competing with Webflow
.

Guardrails for Dashboards and Professional Tools

In analytical dashboards and enterprise tools, credibility and execution speed outweigh novelty. Secondary UX reporting cites a Booking.com A/B test where cutting elaborate screen-entry animations reduced time-to-interaction by 22% with no measurable loss of delight
, and React engineering guides note that animating frequently re-rendered containers degrades responsiveness in data-heavy views
.

Dashboard Surface	Play Policy	Design and Engineering Rationale	Supporting Basis
Empty states & 404s	Safe (with clear status)	Explains missing data, reduces distrust, and provides setup links alongside light personality	

NN/G observational guidance
; Basedash, Apple Music


Success & milestones	Safe (when earned)	Marks completed workflows or FastAPI background jobs without interrupting routine edits	

Practitioner consensus


Onboarding & About pages	Safe (under 2s, skippable)	Sets brand tone early without delaying repeat power-user workflows	

Practitioner consensus


Control feedback	Safe (100–200ms)	Confirms toggles, copies, and button presses immediately via transform/opacity	

Practitioner timing rules


Dense data tables & grids	Forbidden	Sorting, filtering, and polling trigger frequent re-renders; row motion causes CPU churn and jitter	

React engineering consensus


Error states	Play forbidden	Users need calm, explicit recovery text; at most a brief (~300ms) shake paired with clear copy	

Accessibility & UX guidance


Destructive actions	Play forbidden	Delete, revoke, or billing changes demand sober confirmation and clear undo affordances	

UX heuristic guidance


Ambient background loops	Avoid	Competes with reading, drains battery, and violates WCAG 2.2.2 if unpausable past 5s	

WCAG 2.2 & practitioner rules

Keeping playful interactions within strict performance budgets requires animating only compositor-friendly properties (transform and opacity) and banning layout-triggering properties (width, height, top, left, margin) as well as transition: all
. Targeting 60fps animation leaves a frame budget of 1,000 ms / 60 ≈ 16.7 ms per frame to avoid main-thread reflows
, while Core Web Vitals require Interaction to Next Paint (INP) at or below 200ms
. Because developer bundle-optimization heuristics estimate roughly 250ms of CPU execution per 100 KB of uncompressed JavaScript on mid-tier mobile hardware (Snapdragon 680 class)
, heavy celebration modules (canvas-confetti, dotlottie-react) should load via dynamic import() only when triggered
. At the screen level, Ripplix's motion-budget guideline caps any single screen at one hero motion, two to three supporting transitions, and unlimited fast control feedback
.

Accessible playful UI rests on three WCAG 2.2 criteria
 plus strict keyboard and screen-reader discipline:

WCAG 2.2 Criterion	Conformance Level	Practical Requirement for Playful Web UI
2.2.2 Pause, Stop, Hide	Level A	

Auto-playing motion (e.g., Lottie loops) lasting >5s alongside content must expose pause/stop/hide controls or stop after 2–3 cycles


2.3.1 Three Flashes or Below Threshold	Level A	

No easter egg, confetti burst, or rainbow effect may flash more than three times per second


2.3.3 Animation from Interactions	Level AAA	

Interaction-triggered motion (parallax, magnetic pull, hover bursts) must respect prefers-reduced-motion: reduce; secondary summaries note excessive motion discomforts ~10% of users

When prefers-reduced-motion: reduce is active, swap spatial translations, bounces, and zooms for instant state changes or simple opacity dissolves, since W3C guidance excludes pure opacity fades that preserve size, shape, and position from motion-animation restrictions
. For keyboard and screen-reader accessibility, never rely on motion or sound alone to communicate outcomes—pair every animated state change with visible text, icons, or ARIA announcements
. Ensure modal close buttons are never overlapped or delayed by entrance animations
, and scope global keydown easter-egg listeners so they ignore events inside <input>, <textarea>, <select>, and contenteditable fields or when modifier keys are held.

Existing Agent Skills for Frontend Design and Motion

Before authoring a custom skill, evaluate existing Claude Code and cross-agent (agentskills.io) packs. Note that offline video-rendering skills such as artemnovitckii/claude-animation-skills (11 reel-generation skills using Three.js/GSAP/Playwright)
, mattypark/Motion-graphics-skill
, and Remotion promo skills
 produce video files rather than interactive React UIs and are excluded below.

Skill / Pack	Author / Source	License	What It Covers	Verified Gaps for Playful React/FastAPI UI
alive-web	

danielyerushalmi/alive-web (GitHub; Vibecruiser)

	Unverified in retrieved sources	

Listed as a Claude skill ("Play alive web free in your browser"), updated Sep 2026

	Repository source, exact instructions, dependencies, and license could not be verified from available sources
frontend-design	

anthropics/skills (Official Anthropic)

	

Apache-2.0

	

Instruction-only SKILL.md (no scripts); forces intentional aesthetic plans, type/palette tokens, anti-AI-slop review, and restrained motion

	

Minimalist on animation; lacks easter-egg patterns, React library recipes, and FastAPI wiring


impeccable	

pbakaus/impeccable (Paul Bakaus)

	

Apache-2.0

	

24 commands (incl. /delight, /animate, /onboard, /overdrive, /audit, /polish), 62 detection rules, PRODUCT.md/DESIGN.md context, hooks, browser extension

	

Broad design director rather than React/FastAPI easter-egg recipes; installs a native engine binary and hooks


Emil Kowalski Skills	

emilkowalski/skills (12–17 SKILL.md modules reported)

	Unverified in retrieved listings	

Pure Markdown rules (animate, review-animations, gestures, choreograph, pick-ui-library, learn-taste)

	

Focuses on restrained product craft; derivative emilkowalski-motion (nexu-io/open-design) explicitly bans custom cursors and particle effects


/motion (npx motion-ai)	

Motion (motiondivision)

	

MIT (free tier; Motion+ is paid)

	

Current Motion v15 docs, examples, MCP server (mcp.motion.dev), and llms.txt; Motion+ adds MotionScore audits

	Library API reference only; omits dashboard UX guardrails, confetti, and easter eggs
taste-skill	

Leonxlnx/taste-skill

	

MIT

	

Anti-slop frontend system with tunable aesthetic knobs, palettes, typography, and real-browser verification

	Oriented toward landing-page taste rather than React dashboard micro-interactions or easter eggs
ui-ux-pro-max	

nextlevelbuilder/ui-ux-pro-max-skill

	

MIT

	

CSV-backed design intelligence across 5 domains plus React/Next/shadcn stack guidelines and master + overrides persistence

	Recommends broad design systems rather than playful micro-interactions, sound, or easter-egg mechanics
web-design-guidelines & vercel-react-best-practices	

vercel-labs/agent-skills

	Unverified in retrieved listings	

Audits UI files against 100+ rules (a11y, focus, prefers-reduced-motion) and React performance rules (bundles, waterfalls, re-renders)

	Audit and performance playbooks only; do not generate playful interactions or easter eggs
auto-animate skills	

jackspace / secondsky/claude-skills

	Unverified in retrieved listings	

Narrow guides for @formkit/auto-animate (list transitions, SSR safety, reduced motion)

	Single-library scope only

Because impeccable already includes /delight, /animate, /onboard, and /audit under an Apache-2.0 license
, installing pbakaus/impeccable alongside Motion's MIT /motion skill (npx motion-ai) and Vercel's web-design-guidelines gives you the highest coverage with minimal maintenance
. If you want pure Markdown with no hooks or binaries, install Anthropic's frontend-design plus emilkowalski/skills (after checking its repository license)
. All existing skills still leave one specific gap: none encode your exact dashboard surface boundaries, React reduced-motion/dynamic-import guardrails for canvas-confetti and Konami/logo easter eggs, or FastAPI milestone-trigger conventions.

Packaging a Thin Custom Layer for React and FastAPI

Package your gap-filling rules as a portable skill conforming to the agentskills.io open specification, placing the canonical copy in .agents/skills/adding-playful-ui/ (and .claude/skills/ for Claude Code) with no allowed-tools wildcards
. Use the spec's three-tier progressive disclosure so startup context stays tiny while detailed React and FastAPI recipes load only when invoked
.

Skill Artifact	Disclosure Tier and Constraints	Exact Contents to Include
SKILL.md frontmatter	

Tier 1: Startup (~100 tokens)

	

name: adding-playful-ui (1–64 chars, lowercase/hyphens, no claude or anthropic
); third-person description (<1,024 chars, what + when, no XML
); license: MIT; compatibility: React 18/19, FastAPI


SKILL.md body	

Tier 2: Activation (<5,000 tokens recommended)

	Canonical pattern names, safe vs. forbidden dashboard zone matrix, library decision tree (CSS/ViewTransition -> auto-animate -> Motion LazyMotion -> dynamic canvas-confetti -> dotlottie-react), FastAPI signal contract, and verification checklist
references/patterns.md	

Tier 3: On demand (1 level deep; add TOC if >100 lines)

	Timing budgets, WCAG 2.2 flash/autoplay/reduced-motion rules, and behavioral specs for the 11 catalogue patterns
references/react-fastapi-recipes.md	

Tier 3: On demand

	Thin, audited reference snippets for error-prone primitives plus FastAPI response-metadata pattern

Principles vs. copy-paste React snippets: Follow the pattern of anthropics/skills and emilkowalski/skills by putting decision rules and invariants in SKILL.md, and keeping copy-paste snippets strictly in references/ for the specific library defaults agents routinely omit
. Principles adapt cleanly to any Tailwind or shadcn component tree, whereas small audited snippets in references/react-fastapi-recipes.md eliminate recurring defects: wrapping the React root in <MotionConfig reducedMotion="user">
, dynamically importing canvas-confetti with disableForReducedMotion: true
, pausing or freezing Lottie past 2–3 loops
, and guarding useKonamiCode against form inputs. As a recommended architecture for FastAPI endpoints, instruct the skill to emit optional, non-breaking client hints (such as a meta.milestone_unlocked field on completion responses or a dedicated /api/v1/ui/easter-egg endpoint) rather than altering core data schemas or blocking response latency.

Require the agent to pass this verification checklist before completing any task under the skill:

Zone and trust check: Confirm no bounce, magnetic pull, particle burst, or joke copy was added to data tables, error banners, or destructive confirmation flows
.

Reduced-motion check: Verify <MotionConfig reducedMotion="user"> wraps Motion components
, canvas-confetti sets disableForReducedMotion: true
, CSS @media (prefers-reduced-motion: reduce) or @formkit/auto-animate replaces movement with opacity fades or instant updates
, and Lottie loops expose pause controls or freeze on a static frame
.

WCAG 2.2 flash and autoplay check: Verify zero effects exceed three flashes per second (WCAG 2.3.1) and no automatic animation runs past 5 seconds without pause/stop/hide controls (WCAG 2.2.2)
.

Performance and bundle check: Confirm animations touch only transform and opacity (no width/height/top/left or transition: all)
, celebratory libraries load via dynamic import()
, lottie-web uses lottie_light where expressions are absent
, and INP remains ≤ 200ms
.

Keyboard and screen-reader check: Confirm keyboard easter-egg listeners ignore <input>, <textarea>, <select>, and contenteditable targets, logo secrets preserve normal home navigation on single click, close buttons remain unobstructed, and all animated feedback pairs with visible text or ARIA labels
.

Audit and visual check: Run web-design-guidelines or impeccable audit (if installed) and inspect rendered states at desktop and mobile viewports before finalizing
.
```
<!-- SPEC_LOCK BODY END -->
