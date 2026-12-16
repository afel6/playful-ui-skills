---
name: website-easter-eggs
description: Adds opt-in easter eggs to a marketing website, landing pages and portfolio sites that opted in, such as a Konami code, a logo secret where a single click still goes home, a friendly browser console greeting for developers, and a seasonal theme with a start and end date (winter, Halloween). Uses Motion only here, through LazyMotion. Use when an opted-in site wants a secret surprise.
license: MIT
---

# Website easter eggs

Hidden rewards for visitors who go looking, on websites whose owners asked for them. An egg costs a visitor nothing when they never find it: no clutter, no slower load, no keystroke taken from them. This is a separate module from product play: playful-ui-skills:playful-ui owns zones and celebrations, and playful-ui-skills:professional-microinteractions owns control feedback.

It is also the only skill in this plugin that may add Motion, and only on an opted-in website.

The React recipes are written for React 18 and 19; the opt-in flag, the console greeting and the seasonal gate are plain JavaScript.

## When to use

- A marketing website, landing page, portfolio or campaign site whose owner explicitly opted in.
- A Konami code or secret word that unlocks a small surprise.
- A logo secret that rewards repeated clicks.
- A greeting in the browser console for developers who open dev tools.
- A seasonal theme with a fixed start date and end date.

## When not to use

- Any site without the explicit opt-in flag set to `true`.
- Product apps, dashboards, admin tools, intranets and internal tools, even for power users: no keyboard eggs, logo tricks or seasonal effects there.
- Sign-in, checkout, payment, form and error pages of an opted-in site: those pages stay plain.
- Anything that captures keys inside input fields, overrides a shortcut or flashes more than three times a second (WCAG 2.3.1).

## The opt-in flag

One boolean in site configuration, `false` by default. Every recipe checks it with `=== true` before it registers a listener, prints a line or loads a theme, so turning it off removes every egg at once. A request to add an egg to a site that has not opted in is answered by asking the owner, not by adding the flag.

## Konami code

Implement the listener using the manual checks in playful-ui-skills:playful-ui and [references/recipes.md](references/recipes.md). It must add no listener unless opt-in is exactly `true`, ignore keys typed in input, textarea, select and contenteditable targets, ignore held modifiers, repeats and composition, match letters case-insensitively, and never call `preventDefault`. The unlocked surprise:

- says what happened in visible text or through `aria-live`; anything that covers content closes with Escape or a button;
- never flashes more than three times a second, and stays still under reduced motion;
- runs no longer than 5 s unless it has a pause control (WCAG 2.2.2).

## Logo secrets

- Live in the brand chrome only (header logo, footer mark).
- A single click still goes home: the logo stays a normal link, and the secret never cancels or delays navigation.
- The secret counts rapid clicks separately (for example five within 1.5 s) and settles when spammed: a cool-down, one reveal at a time, nothing that grows without limit.
- Keyboard and screen-reader users get the plain link; the reveal carries text, and if it covers anything it closes with Escape or a button.

## Console greeting

- One `console.info` call at start-up, behind the opt-in flag and printed once per page.
- Never in error logs: not from an error handler, a logging wrapper or monitoring instrumentation, so production error logs stay clean.
- Never stack details, internal hostnames, build numbers, keys or anything about the visitor.
- Zero interface footprint: nothing on the page changes.

## Seasonal themes

- Every theme has a start date and an end date, both required; outside that window the code path is inert.
- The date check is a safety net, not the cleanup: remove the theme from the code after the season ends.
- Loaded only while in season through the project's established lazy-loading mechanism; it never slows the first load, never covers or hides controls, and never replaces the logo's home link.
- Reduced motion gets a still variant (colour, illustration) with no falling or drifting particles.

## Motion, on opted-in websites only

The library decision tree lives in playful-ui-skills:playful-ui; Motion is its step 4 and is reached only here.

- Use `m` components inside `LazyMotion`, with the animation features loaded lazily, never the full `motion` component.
- Wrap the tree in `<MotionConfig reducedMotion="user">`: Motion ignores the OS setting unless told to (research report L303).
- Animate opacity and transform values (x, y, scale, rotate) only.
- Use a dependency already present in the project, or add a pinned, reviewed version through the project's normal package manager with the user's approval. Follow its official API documentation.

## Recipes

Illustrative code and manual integration steps for the opt-in flag, Konami listener, logo secret, console greeting, seasonal gate and LazyMotion setup: [references/recipes.md](references/recipes.md).

## Before finishing

- The opt-in flag is checked with `=== true` in every recipe used.
- The logo's single click still goes home with the secret in place.
- The console greeting appears once and never from an error path.
- Each seasonal theme has a start date and an end date, and a note to remove it afterwards.
- Motion code sits under `<MotionConfig reducedMotion="user">` with `LazyMotion` and `m`.
- Nothing flashes more than three times a second; every reveal has text, and anything that covers content closes with Escape.
