---
name: playful-ui
description: Adds earned delight to product UI, such as a friendlier empty state with an illustration, a playful 404, onboarding and first-run tours kept skippable, or a celebration moment with a short confetti burst when a user completes setup or finishes a checklist, a milestone, a 7-day streak or a goal. Picks the lightest library and honours reduced motion with explicit manual guardrails. Use to celebrate wins.
license: MIT
---

# Playful UI

Play belongs in a product only where it costs the user nothing: no time, no trust, no attention they needed for the task. This skill is the thin layer that decides where that is. It holds the zone matrix, the motion budget, the library decision tree, a 16-pattern catalogue and manual guardrails for applying them. Visual direction, motion craft and audits come from the skills it composes with.

Professional by default: an interface ships with plain, task-serving feedback, and play is opt-in, earned and skippable. Written for React 18 and 19 apps; server-signalled milestones come from a FastAPI backend through playful-ui-skills:fastapi-milestones.

## When to use

- An empty state or a 404 page needs warmth as well as a clear status and a way forward.
- A user finished something that matters: first project, setup checklist, a goal, a streak.
- Onboarding, a first-run tour or an about page should set a tone, under 2 s and skippable.
- Someone asks for delight, a celebration moment or a friendlier screen in a product.

## When not to use

- Sign-in and authentication, payments, billing and checkout: no play at all.
- Forms and data entry, error states, destructive actions (delete, revoke, plan changes): no play. Their control feedback belongs to playful-ui-skills:professional-microinteractions.
- Dense data tables, grids and analytical views: sorting, filtering and polling re-render often, and row motion turns into jitter.
- Anything that delays or hides the task, and ambient background loops.
- Easter eggs (Konami code, logo secrets, console greetings, seasonal themes): only on opted-in websites, through playful-ui-skills:website-easter-eggs.
- Emitting the milestone from the server: playful-ui-skills:fastapi-milestones.

## Compose, do not duplicate

| Need | Use |
| --- | --- |
| Personality, motion and audit passes | impeccable: /delight, /animate, /onboard, /audit |
| Visual direction for the surface | frontend-design |
| Motion craft (easing, choreography, gestures) | emil:animate, emil:choreograph, emil:gestures |
| A page that feels alive without play | section-team:alive-web |
| An optional second audit | web-design-guidelines, if available |

This skill adds only what those lack: where play may go, how much, which library, and the guardrails that keep it accessible.

## Zones

| Surface | Play | Rule |
| --- | --- | --- |
| Empty states and 404 pages | Safe, with a clear status | Say why it is empty (no data yet, filters matched nothing, or the load failed) and offer the action that fills it |
| Success and milestones | Safe when earned | Marks a finished workflow or a background job; never routine saves or edits |
| Onboarding and about pages | Safe under 2 s, skippable | Sets the tone once; a repeat visitor is never slowed |
| Marketing and opted-in websites | Safe when the site opted in | Through playful-ui-skills:website-easter-eggs |
| Control feedback | Professional only | 100-200 ms through transform and opacity, via playful-ui-skills:professional-microinteractions |
| Auth, payments and billing | Forbidden | Calm, plain, predictable |
| Forms and data entry | Forbidden | Validation feedback only |
| Error states | Forbidden | Recovery copy; at most a brief shake of about 300 ms |
| Destructive actions | Forbidden | Sober confirmation and a clear undo |
| Dense data tables and grids | Forbidden | No row or cell motion |
| Ambient background loops | Avoid | They compete with reading and drain batteries |
| Anything that delays or hides the task | Forbidden | The task always wins |

## Motion budget

- Per screen: one hero motion, two or three supporting transitions, and any number of fast control responses (research report L460).
- Animate transform and opacity only. Never width, height, top, left or margin, and never `transition: all`.
- A 60 fps frame leaves about 16.7 ms of work (research report L456); interactions keep INP at or below 200 ms (research report L457).
- Defer loading heavy celebration modules until the moment they fire, using the project's established lazy-loading mechanism.

## Library decision tree

Start at step 1. Each step up adds weight, so it needs a reason the step below cannot meet; write that reason down in the change.

For any library in this tree, use a dependency already present in the project or, with the user's approval, bring in a pinned, reviewed version through the project's established dependency process.

1. **Plain CSS**: Start here. Transitions and keyframes on transform and opacity, `@starting-style` for entry, and `@media (prefers-reduced-motion: reduce)` for the calm path. The zero-bundle baseline for hover, press, reveals and small state changes.
2. **View Transitions API**: Step up when a route or a whole view swaps and the user should see what moved (a cross-fade or a shared element). Zero bundle. Feature-check the document's `startViewTransition` method and fall back to the instant swap; skip it under reduced motion.
3. **FormKit AutoAnimate**: Step up when list children are added, removed or reordered and CSS cannot animate the exit. One hook on the parent; it turns itself off when the user asks for reduced motion.
4. **Motion (LazyMotion + m, opted-in websites only)**: Step up when an opted-in website needs unmount exits, interruptible springs, gestures or a timeline that CSS cannot express. Only through playful-ui-skills:website-easter-eggs, always `m` inside LazyMotion under `<MotionConfig reducedMotion="user">` (about 4.6-5 kB against about 33-34 kB for the full component, research report L295).
5. **canvas-confetti**: Step up when an earned milestone deserves a particle burst. Load the library only when the moment fires, pass `disableForReducedMotion: true`, rate-limit it, cap it per session, support Escape dismissal, and end it before 5 s.
6. **dotLottie**: Step up when a bespoke vector illustration of more than 2 s (onboarding, an empty state) cannot be drawn in CSS or SVG. Use the LottieFiles dotLottie web player (or its React wrapper) only when needed, with its wasm self-hosted and preloaded. Pause it off-screen, cap it at three loops and provide a still fallback. Avoid the full lottie-web build under a strict CSP; use lottie_light only where the file has no expressions.

## Pattern catalogue

Detail, sketches, accessibility and performance notes for each are in the Pattern catalogue reference.

| Pattern | Owner |
| --- | --- |
| Hover and press feedback | playful-ui-skills:professional-microinteractions |
| Magnetic buttons, cursor effects | this skill (hero calls to action and creative sites only) |
| Confetti and celebrations | this skill |
| Skeleton and loading play, empty-state play | this skill |
| Keyboard easter eggs, logo-click and hover secrets, console greetings, seasonal touches | playful-ui-skills:website-easter-eggs |
| Sound toggles | this skill (user-enabled, muted by default) |
| Scroll-driven reveals, page transitions, drag and swipe gestures | this skill |
| Toasts and notifications, haptics | playful-ui-skills:professional-microinteractions |

## Guardrails

The manual implementation checklist and examples are in the Guards reference. Apply the relevant checks in the app rather than assuming a helper is provided.

- Read the user's reduced-motion preference and honor changes while the page is open.
- Validate the milestone fields and types exactly; check that it is earned, not already seen, and allowed by the user's motion preference before celebrating.
- Keep confetti to one short, non-blocking burst per milestone; rate-limit it, cap it per session, support Escape dismissal, and end it before 5 s.
- Pause decorative animation when it leaves view, end after at most three loops, show a still frame for reduced motion, and show a useful still-image fallback on load failure.
- Register keyboard easter eggs only after explicit website opt-in; ignore typing, modifiers and repeats, and never cancel a default action.

## Milestones from the server

Celebrate only what the server marked: the `meta` object's `milestone_unlocked` field from playful-ui-skills:fastapi-milestones. Manually validate its exact fields, confirm it is new and explicitly celebratable, and apply the motion and rate limits above. The outcome is always written as visible text or announced through `aria-live`; the burst is a garnish on top, and it is skipped entirely when the user prefers reduced motion.

## Invariants

- Every pattern has a reduced-motion path: movement becomes an instant change or an opacity fade.
- Never motion or sound alone: every animated outcome also has visible text, an icon with a label, or an ARIA announcement.
- Modal close buttons are never covered or delayed by an entrance animation.
- No effect flashes more than three times a second (WCAG 2.3.1); motion that would run past 5 s can be paused or stops itself (WCAG 2.2.2).
- Sound is user-enabled and muted by default, with a visible mute control.

## Verification checklist

Pass every check before calling a task under this skill finished.

1. **Zone and trust check**: no bounce, magnetic pull, particle burst or joke copy in data tables, error banners, destructive confirmations, auth, payments or forms.
2. **Reduced-motion check**: `<MotionConfig reducedMotion="user">` wraps any Motion components; canvas-confetti gets `disableForReducedMotion: true`; CSS `@media (prefers-reduced-motion: reduce)` or FormKit AutoAnimate turns movement into opacity fades or instant updates; Lottie freezes on a static frame.
3. **Flash and autoplay check**: nothing flashes more than three times a second, and no automatic motion runs past 5 s without pause, ending or hiding.
4. **Performance and bundle check**: only transform and opacity animate; defer celebration-library loading until needed; lottie_light only where expressions are absent; INP stays at or below 200 ms.
5. **Keyboard and screen-reader check**: key listeners ignore input, textarea, select and contenteditable targets; a logo keeps its single-click trip home; close buttons stay reachable; every animated outcome has text or an ARIA label.
6. **Audit and visual check**: run the impeccable /audit or web-design-guidelines if available, then look at the rendered states at desktop and mobile widths.
