# Manual guardrails for playful UI

These are implementation checks, not a bundled runtime. Apply them directly in the app and adapt each example to its existing architecture.

## Reduced motion

Read `prefers-reduced-motion: reduce` before starting motion, and respond if the preference changes while the page is open. CSS should have a complete still-state baseline:

```css
.celebration {
  opacity: 1;
}

@media (prefers-reduced-motion: no-preference) {
  .celebration {
    animation: arrive 180ms ease-out;
  }
}
```

For Motion components, place them under `<MotionConfig reducedMotion="user">`. Avoid motion when reduced motion is requested; do not rely on a library default.

## Milestone validation

Before any celebration, validate `meta.milestone_unlocked` as an ordinary JSON object. It must have exactly the keys `id`, `kind`, `dedupe_key`, `occurred_at` and `celebrate`.

- `id`: lowercase ASCII letters, digits and hyphens; 1–64 characters; begins with a letter or digit.
- `kind`: `first-run-complete`, `setup-complete`, `goal-reached`, `streak` or `custom`.
- `dedupe_key`: ASCII letters, digits, colon, underscore and hyphen; 1–128 characters.
- `occurred_at`: a real UTC timestamp in `YYYY-MM-DDTHH:MM:SS[.fraction]Z` form, with 1–6 fractional digits if present.
- `celebrate`: exactly a JSON boolean. Never coerce `1`, `0`, `"true"` or `null`.
- Reject missing or additional keys, duplicate JSON keys, invalid types, personal data and free text.

Skip absent or `null` hints, hints not explicitly marked `true`, a key already celebrated on this device, and every hint while reduced motion is enabled. Record a dedupe key only after a celebration actually starts.

## Confetti

Use confetti only for a server-signaled, earned milestone, never for a routine save or repeated action. Keep the effect decorative and non-blocking, and always render the milestone as visible text or announce it through `aria-live`.

- Load the effect only when it is needed, not in the initial page bundle.
- Pass the library's reduced-motion option and skip the effect entirely when reduced motion is enabled.
- Rate-limit bursts and cap them per session; a practical starting point is one burst per milestone, at least 30 seconds between bursts and no more than three per session.
- Let Escape dismiss the effect without preventing its normal action or stopping event propagation.
- Stop the burst within 3 seconds; never let it run for 5 seconds or longer.
- Ensure the canvas never intercepts clicks and clear it when the effect ends.

## Decorative vector animation

If a Lottie animation is necessary, prefer a lightweight player and self-host its runtime assets. Keep the animation decorative and hidden from assistive technology when its meaning is already conveyed in text.

- Use a static image or frame when reduced motion is enabled.
- Pause when the animation is off-screen and stop after at most three loops.
- Provide a useful still-image fallback if loading fails; report unexpected errors through the app's normal error handling.
- Never use the full lottie-web build where expressions may invoke `eval`; use a strict CSP-compatible build and verify the asset contains no expressions.

## Keyboard easter eggs

Only register a listener when the website owner explicitly opted in. Ignore key events originating in inputs, textareas, selects or editable content; ignore modifier chords, repeats and composition. Never call `preventDefault` or stop propagation. Announce an unlock in text, keep the default action intact, and offer Escape or a visible close control if the effect covers content.

## List animation

For an added, removed or reordered list, an existing lightweight list-animation library may be used if it honors reduced motion. Otherwise, leave the list still. Never animate rows in a dense table or grid.

## Scroll-driven reveal

Keep all content visible without animation. A scroll reveal may add a small transform and opacity change only when the browser supports it and the user has not requested reduced motion:

```css
@keyframes reveal-in {
  from {
    opacity: 0;
    transform: translateY(16px);
  }
}

@media (prefers-reduced-motion: no-preference) {
  @supports (animation-timeline: view()) {
    .reveal {
      animation: reveal-in linear both;
      animation-timeline: view();
      animation-range: entry 0% entry 60%;
    }
  }
}
```

Put `animation-timeline` after the `animation` shorthand. Never hide content in a default style and reveal it with script.

## Page transitions

Feature-check `document.startViewTransition`; if unavailable or reduced motion is enabled, update the view immediately. Move focus to the new view's main heading after the update. Keep transitions brief and never chain them.

## Swipe to dismiss

A swipe must never be the only way to dismiss something: provide a visible, keyboard-accessible Dismiss button that does the same job. Set `touch-action: pan-y` so vertical scrolling remains available. Under reduced motion, keep the card still while the action works normally. Never make a destructive action swipe-only or omit its undo.

## Final review

- Play is opt-in and earned; authentication, payment, billing, forms, errors, destructive actions and dense data views remain sober.
- Every effect has a still or reduced-motion path and is paired with visible or announced text.
- No flashing above three times per second, no motion that blocks controls, and no animation that runs beyond 5 seconds without a pause, stop or hide control.
- Animate transform and opacity only; avoid `transition: all` and layout-property animation.
