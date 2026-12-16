---
name: professional-microinteractions
description: Adds subtle, task-serving feedback to professional UI, such as hover and pressed states on buttons, keyboard focus ring visibility, copy to clipboard confirmation, toggle and saved status, a small Saved check after autosave in an editor, and skeleton loading placeholders instead of a spinner. Timing 100-200 ms with transform and opacity only. Use for responsive clicks and quick confirmation cues.
license: MIT
---

# Professional microinteractions

Feedback that tells the user their action landed, and nothing more. Each cue answers one question (did my click register, did it save, where is focus, is the data coming) and gets out of the way. No celebration, no jokes, no personality beats: this is the default layer for every product surface, including the ones where play is forbidden. Playful moments are a separate decision made in playful-ui-skills:playful-ui.

Written for React 18 and 19 apps styled with plain CSS, Tailwind or a component kit; the rules hold for any stack.

## When to use

- Hover and pressed states on buttons, icon buttons and toolbar controls.
- A visible keyboard focus ring.
- Confirmation after copy to clipboard, a preference toggle, a save or an autosave.
- Skeleton placeholders while real data is on its way.
- A brief error cue on a field group, paired with copy that says how to recover.

## When not to use

- Celebrations, confetti, milestones, delight or a friendlier empty state: playful-ui-skills:playful-ui decides those, in safe zones only.
- Easter eggs of any kind: playful-ui-skills:website-easter-eggs, on opted-in websites only.
- Screen-entry animations in dashboards and tools: content appears at once.
- Motion on rows or cells of dense tables and grids, even subtle.
- Any cue that delays the result it confirms or blocks the next click.

## Timing

| Cue | Duration | Source |
| --- | --- | --- |
| Hover, press, toggle, copy confirmation | 100-200 ms | research report L431 |
| Upper bound for any control feedback | never over 500 ms | research report L32 |
| Error cue (horizontal shake on the field group) | about 300 ms, once | research report L441 |
| Status text ("Copied", "Saved") | stays about 2 s, then clears | practitioner choice |
| Skeleton | only while data is pending; no artificial delay | research report L102 |

Interactions keep INP at or below 200 ms (research report L457): feedback starts on the same frame as the input and never waits for the network.

## Safe and forbidden

Safe: pressed scale on buttons, opacity on hover for pointer devices, a static or instant focus ring, a status line that appears and fades, a check icon beside "Saved", a skeleton that matches the final layout, a single short shake with an error message.

Forbidden: bounce, overshoot springs, particles, confetti, playful or joking copy, screen-entry choreography in dashboards, staggered row entrances, skeletons shown for data that is already there, spinners that loop past 5 s with no progress text, layout-property animation, `transition: all`.

## Rules

- Animate transform and opacity only. Name each property in a transition (`transition: transform 120ms ease-out, opacity 120ms ease-out`); never width, height, top, left, margin, padding, and never `transition: all`.
- Under `@media (prefers-reduced-motion: reduce)` movement becomes an instant change or an opacity fade, the skeleton shimmer stops, and the error shake is dropped while its message stays.
- Every confirmation has text. Use `role="status"` with `aria-live="polite"` for "Copied" and "Saved"; use `role="alert"` or `aria-describedby` for an error with its recovery copy. A check icon is decoration (`aria-hidden="true"`); the word carries the meaning.
- Focus stays visible: `:focus-visible` gets a clear outline with an offset, never removed, never animated in a way that hides it.
- Hover styles apply under `@media (hover: hover)` only; touch gets the pressed state on `:active`.
- The control stays usable during its own feedback: a second click is never swallowed by an animation.
- Write copy that names the result ("Link copied", "Changes saved") and, for errors, what to do next ("Copy failed. Select the link and copy it manually.").

## Snippets

Copy-paste CSS and React for each cue, with the reduced-motion block: references/snippets.md.

## Before finishing

- Only transform and opacity change; no `transition: all` in the diff.
- Each cue has text or an ARIA status, and works with motion turned off.
- No cue is slower than 500 ms, and the error cue is about 300 ms with recovery copy.
- Focus is visible on every interactive element by keyboard.
- No screen-entry animation in a dashboard and no row motion in a table.
