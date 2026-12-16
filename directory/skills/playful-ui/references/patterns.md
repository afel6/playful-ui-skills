# Pattern catalogue

## Contents
- [Budgets and accessibility rules](#budgets-and-accessibility-rules)
- [1. Hover and press feedback](#1-hover-and-press-feedback)
- [2. Magnetic buttons](#2-magnetic-buttons)
- [3. Cursor effects](#3-cursor-effects)
- [4. Confetti and celebrations](#4-confetti-and-celebrations)
- [5. Skeleton and loading play](#5-skeleton-and-loading-play)
- [6. Empty-state play](#6-empty-state-play)
- [7. Keyboard easter eggs](#7-keyboard-easter-eggs)
- [8. Logo-click and hover secrets](#8-logo-click-and-hover-secrets)
- [9. Console greetings](#9-console-greetings)
- [10. Sound toggles](#10-sound-toggles)
- [11. Seasonal touches](#11-seasonal-touches)
- [12. Scroll-driven reveals](#12-scroll-driven-reveals)
- [13. Toasts and notifications](#13-toasts-and-notifications)
- [14. Haptics](#14-haptics)
- [15. Page transitions](#15-page-transitions)
- [16. Drag and swipe gestures](#16-drag-and-swipe-gestures)

Sixteen patterns, each with an owner skill. Read the budgets first: they apply to every pattern below. Manual implementation checks for several patterns are in [guards.md](guards.md).

## Budgets and accessibility rules

Performance
- Animate transform and opacity only. Never animate width, height, top, left or margin, and never write `transition: all` (research report, L455).
- At 60 fps a frame lasts about 16.7 ms, so every effect must finish its per-frame work inside that (research report, L456).
- Keep Interaction to Next Paint (INP) at or below 200 ms (research report, L457).
- Defer heavy celebration modules (canvas-confetti, @lottiefiles/dotlottie-web) until the moment is triggered, using the project's established lazy-loading mechanism (research report, L459). Prefer the dotLottie runtime; avoid the full lottie-web build, and use lottie_light where the file has no expressions.
- Per screen: one hero motion, two or three supporting transitions, unlimited fast control feedback (research report, L460).

Accessibility
- WCAG 2.2.2: motion that runs over 5 s beside content needs pause, stop or hide, or must stop after 2-3 cycles; the guards stop Lottie after 3 loops (research report, L469).
- WCAG 2.3.1: nothing may flash more than three times per second (research report, L474).
- WCAG 2.3.3: motion triggered by interaction respects `prefers-reduced-motion` (research report, L479).
- Under reduced motion, movement becomes an instant change or an opacity fade (research report, L481).
- Never use motion or sound alone: pair every animated outcome with visible text, an icon or an ARIA announcement (`aria-live`) (research report, L482).
- Modal close buttons are never overlapped or delayed by entrance animations (research report, L483).

## Patterns

### 1. Hover and press feedback
- **Owner:** playful-ui-skills:professional-microinteractions
- **What it is:** A short shift of transform or opacity when a control is hovered, focused or pressed, so the click feels acknowledged.
- **When to use:** Buttons, toggles, copy actions and any control that needs instant confirmation; 100-200 ms keeps it invisible as animation and visible as feedback.
- **When not to use:** On static cards that do nothing, on anything that shifts layout, or when the effect runs longer than 500 ms.
- **Sketch:** An example lives in [the snippet reference](../../professional-microinteractions/references/snippets.md) of playful-ui-skills:professional-microinteractions.
- **Accessibility:** Keep a visible focus style that does not depend on the motion; the state change must also show in colour or text, not only movement.
- **Performance:** Transform and opacity only; no layout properties, no `transition: all`. Unlimited per screen.
- **Reduced motion:** Drop the movement and keep the colour or opacity change, applied instantly.

### 2. Magnetic buttons
- **Owner:** playful-ui-skills:playful-ui
- **What it is:** A button drifts a few pixels toward an approaching pointer and settles back when the pointer leaves.
- **When to use:** One isolated hero call to action, or a marketing page with generous white space around it.
- **When not to use:** Dense toolbars and forms, where a moving hit target hurts pointer precision.
- **Sketch:**
  ```js
  const PULL = 0.25;
  export function attachMagnet(button, win) {
    if (win.matchMedia("(prefers-reduced-motion: reduce)").matches) return () => {};
    const move = (e) => {
      const r = button.getBoundingClientRect();
      const dx = e.clientX - (r.left + r.width / 2);
      const dy = e.clientY - (r.top + r.height / 2);
      button.style.transform = `translate(${dx * PULL}px, ${dy * PULL}px)`;
    };
    const rest = () => { button.style.transform = ""; };
    button.addEventListener("pointermove", move);
    button.addEventListener("pointerleave", rest);
    return () => {
      button.removeEventListener("pointermove", move);
      button.removeEventListener("pointerleave", rest);
    };
  }
  ```
- **Accessibility:** Keyboard focus never moves the button; its visible text label and focus ring stay identical with or without the pull.
- **Performance:** Writes transform only, from a pointer event, with no layout reads beyond one rect.
- **Reduced motion:** The effect is not attached at all, so the button stays still.

### 3. Cursor effects
- **Owner:** playful-ui-skills:playful-ui
- **What it is:** A trailing ring, particles or a lens that follows the pointer.
- **When to use:** Exploratory media, inspection widgets and creative sites where the pointer is part of the experience.
- **When not to use:** Productivity apps and dashboards. Never hide the native pointer there; a decoration that replaces it costs precision.
- **Sketch:**
  ```css
  .cursor-ring {
    position: fixed;
    inset: 0 auto auto 0;
    pointer-events: none;
    transform: translate(var(--x, 0), var(--y, 0));
    transition: opacity 120ms ease-out;
  }
  @media (prefers-reduced-motion: reduce) {
    .cursor-ring { display: none; }
  }
  ```
- **Accessibility:** The native pointer stays visible; the ring is decoration (`aria-hidden="true"`) and carries no information that needs text.
- **Performance:** Update the two custom properties inside `requestAnimationFrame`, and render nothing on touch devices.
- **Reduced motion:** The ring is removed and the ordinary pointer remains.

### 4. Confetti and celebrations
- **Owner:** playful-ui-skills:playful-ui
- **What it is:** A short canvas burst for a rare, earned milestone such as a finished setup or a perfect audit score.
- **When to use:** Once per real milestone, announced by the server, when the person has just achieved it.
- **When not to use:** Routine saves, edits or any repeated action. Never let the canvas block clicks; the burst is rate-limited, ends on Escape and ends by itself in under 5 s.
- **Sketch:** Apply the manual confetti guardrails in [guards.md](guards.md); load the effect only when the earned milestone fires.
- **Accessibility:** Always render a visible text line or an `aria-live="polite"` announcement of the milestone; the burst alone says nothing to a screen reader.
- **Performance:** Load the module on first trigger using the project's established lazy-loading mechanism; the default canvas ignores pointer events and is cleared when the burst ends.
- **Reduced motion:** The gate refuses to fire, and the effect itself also sets its reduced-motion option; the text line still appears.

### 5. Skeleton and loading play
- **Owner:** playful-ui-skills:playful-ui
- **What it is:** Placeholder blocks shaped like the final layout, with an optional light status line or pull-to-refresh flourish.
- **When to use:** Real asynchronous waits where visible progress lowers the urge to leave.
- **When not to use:** Never add an artificial delay of more than 2 s to a screen that is ready, and never loop an animation past 5 s without a pause.
- **Sketch:**
  ```css
  .skeleton {
    background: var(--skeleton-fill, #e6e6e6);
    animation: skeleton-pulse 1.2s ease-in-out 4;
  }
  @keyframes skeleton-pulse {
    50% { opacity: 0.55; }
  }
  ```
- **Accessibility:** Give the container `aria-busy="true"` and a visually hidden "Loading" text; switch both off when content arrives.
- **Performance:** Opacity pulse only; blocks reserve the final size so nothing shifts when data lands.
- **Reduced motion:** Remove the animation and show flat blocks.

### 6. Empty-state play
- **Owner:** playful-ui-skills:playful-ui
- **What it is:** A small illustration, mini-demo or playful 404 in a panel that has no data.
- **When to use:** Always paired with an explanation of why the panel is empty and the action that fills it.
- **When not to use:** When the reason is unclear. Say which case applies: no data yet, filters matched nothing, or the load failed; each needs different words and a different action.
- **Sketch:**
  ```jsx
  function EmptyPanel({ reason, onAction }) {
    const copy = {
      "no-data": ["No reports yet", "Create report"],
      "no-match": ["No results match these filters", "Clear filters"],
      failed: ["The list did not load", "Try again"],
    }[reason];
    return (
      <section role="status">
        <p>{copy[0]}</p>
        <button type="button" onClick={onAction}>{copy[1]}</button>
      </section>
    );
  }
  ```
- **Accessibility:** The explanation and the action are real text and a real button; the illustration is decorative with empty alt text.
- **Performance:** A static image or one light loop; no timers.
- **Reduced motion:** Show the still frame of any animation.

### 7. Keyboard easter eggs
- **Owner:** playful-ui-skills:website-easter-eggs
- **What it is:** A hidden key sequence, such as the Konami code, that unlocks a small mode.
- **When to use:** Only on websites that opted in, for power users who go looking; no baseline clutter.
- **When not to use:** Inside inputs, text areas, selects or editable regions, and never with an effect that flashes over three times a second.
- **Sketch:** See the opt-in [recipe](../../website-easter-eggs/references/recipes.md) in playful-ui-skills:website-easter-eggs and the manual keyboard checks in [guards.md](guards.md).
- **Accessibility:** The unlocked change is also announced in text; the listener never calls preventDefault, so typing and shortcuts keep working.
- **Performance:** One keydown listener, removed on unmount.
- **Reduced motion:** Unlock a static variant, with no movement.

### 8. Logo-click and hover secrets
- **Owner:** playful-ui-skills:website-easter-eggs
- **What it is:** The brand mark cycles icons or shows credits when tapped or hovered.
- **When to use:** Brand chrome only, as a reward for curiosity.
- **When not to use:** When it replaces the expected result of a single click, which is going home. A single click keeps navigating; the secret needs repeated clicks, and it settles when spammed.
- **Sketch:** See the [recipe](../../website-easter-eggs/references/recipes.md) in playful-ui-skills:website-easter-eggs.
- **Accessibility:** The logo remains a link with an accessible name the secret never changes; a reveal shows visible text and is announced through `aria-live`.
- **Performance:** Swap an image or a transform; debounce rapid clicks.
- **Reduced motion:** Switch icons instantly with no spin or bounce.

### 9. Console greetings
- **Owner:** playful-ui-skills:website-easter-eggs
- **What it is:** A friendly message or ASCII art printed to the browser console for engineers who open it.
- **When to use:** Public websites, where it has no visible footprint.
- **When not to use:** Never in the error log, and never with stack details, paths or internal names.
- **Sketch:** See the [recipe](../../website-easter-eggs/references/recipes.md) in playful-ui-skills:website-easter-eggs.
- **Accessibility:** Nothing is rendered on the page, so there is nothing to announce; keep it out of the visible interface.
- **Performance:** One call at start-up; no polling.
- **Reduced motion:** Not applicable, because it produces no motion.

### 10. Sound toggles
- **Owner:** playful-ui-skills:playful-ui
- **What it is:** A quiet chime for a confirmation or an error, behind a switch the person controls.
- **When to use:** Focused flows where the person turned sound on.
- **When not to use:** Never on by default, never autoplaying in shared spaces, and never stacking when a control is clicked quickly.
- **Sketch:**
  ```js
  let muted = true; // muted by default
  export const setMuted = (value) => { muted = value; };
  export function chime(audio) {
    if (muted) return;
    audio.currentTime = 0; // restart so rapid clicks do not overlap
    audio.play().catch((error) => {
      if (error.name !== "NotAllowedError") reportError(error); // blocked autoplay stays silent
    });
  }
  ```
- **Accessibility:** Provide an explicit mute toggle with a text label; the same outcome also appears as visible text or an `aria-live` message.
- **Performance:** Preload one short file on opt-in only.
- **Reduced motion:** Sound is not motion, so keep the mute default; pair it with visible text.

### 11. Seasonal touches
- **Owner:** playful-ui-skills:website-easter-eggs
- **What it is:** A time-boxed twist for a holiday or an event, such as a logo variation or a small game.
- **When to use:** Short seasonal windows, with a start date and an end date written in the code.
- **When not to use:** After the end date, which means the code is removed then; never when it slows loading or covers a control.
- **Sketch:** See the [recipe](../../website-easter-eggs/references/recipes.md) in playful-ui-skills:website-easter-eggs.
- **Accessibility:** The page works the same without it; any new text is real text.
- **Performance:** Lazy-load assets only inside the date window.
- **Reduced motion:** Show a still variant of the decoration.

### 12. Scroll-driven reveals
- **Owner:** playful-ui-skills:playful-ui
- **What it is:** A section fades and rises a few pixels as it scrolls into view, driven by the CSS scroll timeline instead of a scroll listener.
- **When to use:** Marketing pages, long-form stories and about pages, once per section, where the reveal helps the eye follow the page.
- **When not to use:** Dashboards, forms, docs and dense tables, or anything that must be read at once; never hide content until it scrolls in.
- **Sketch:** CSS `animation-timeline: view()` inside `@supports` and a no-preference media query; an example is in [guards.md](guards.md).
- **Accessibility:** The text is complete and visible with no animation, so screen readers and keyboard users lose nothing; nothing needs an announcement.
- **Performance:** Transform and opacity on the compositor with no script; a browser without scroll timelines skips the rule and shows the content.
- **Reduced motion:** The rule sits inside `prefers-reduced-motion: no-preference`, so the content stays still.

### 13. Toasts and notifications
- **Owner:** playful-ui-skills:professional-microinteractions
- **What it is:** A short, polite message that confirms a finished action whose result is not on screen, such as "Report exported", and leaves by itself.
- **When to use:** One confirmation at a time, after an action the user started.
- **When not to use:** Errors that need action, form validation, or the only copy of important information; those stay inline and persistent. Never stack toasts.
- **Sketch:** An example lives in [the snippet reference](../../professional-microinteractions/references/snippets.md) of playful-ui-skills:professional-microinteractions.
- **Accessibility:** The `role="status"` region stays mounted so each message is announced; a Dismiss button is always present and the message stays at least 5 s.
- **Performance:** One region and a 160 ms opacity and transform entry; no layout animation.
- **Reduced motion:** The entry animation is removed; the message still appears and is announced.

### 14. Haptics
- **Owner:** playful-ui-skills:professional-microinteractions
- **What it is:** A 10 ms vibration that confirms a tap in a phone web app, through the Vibration API.
- **When to use:** Only behind a user setting that is off by default, for a confirmed action.
- **When not to use:** Never as the only feedback, never on every tap, and never where it is expected to work everywhere: iOS Safari has no `navigator.vibrate` and desktop hardware cannot vibrate.
- **Sketch:** An example lives in [the snippet reference](../../professional-microinteractions/references/snippets.md) of playful-ui-skills:professional-microinteractions.
- **Accessibility:** Always pair it with a visible or announced change; some users cannot feel vibration and some find it unpleasant, so the setting stays opt-in.
- **Performance:** One short call from a user gesture; the helper returns false when the API is missing.
- **Reduced motion:** The reduced-motion query does not cover vibration; the off-by-default setting does.

### 15. Page transitions
- **Owner:** playful-ui-skills:playful-ui
- **What it is:** A cross-fade or a short shared-element morph when a route or view swaps, through the View Transitions API (decision tree step 2).
- **When to use:** Navigation between related views where seeing what moved helps orientation, such as a list to its detail view.
- **When not to use:** Form submissions, error pages, auth and payment flows, or any swap where the wait would slow the task.
- **Sketch:** Feature-check the View Transitions API for same-document swaps and use the `@view-transition` rule for multi-page sites; manual checks are in [guards.md](guards.md).
- **Accessibility:** Move focus to the new view's main heading after the swap, so its text tells screen readers where they are; the transition carries no meaning on its own.
- **Performance:** Zero bundle; the browser snapshots both views and animates on the compositor. Keep it short and never chain transitions.
- **Reduced motion:** `swapView` updates the DOM directly with no transition, and the cross-document rule sits inside a no-preference media query.

### 16. Drag and swipe gestures
- **Owner:** playful-ui-skills:playful-ui
- **What it is:** Swipe a card sideways to dismiss it, with the card following the pointer.
- **When to use:** Touch-first lists and notification stacks where a swipe is the expected shortcut.
- **When not to use:** Never as the only way: a visible Dismiss button does the same job (WCAG 2.5.7). Not for destructive actions without undo, and not in dense data tables.
- **Sketch:** Pointer Events with `touch-action: pan-y` and a visible Dismiss button; manual checks are in [guards.md](guards.md).
- **Accessibility:** The Dismiss button, with its visible text, is reachable by keyboard, and the 80 px threshold stops accidental swipes.
- **Performance:** Transform only and no layout reads during the move; pointer capture keeps the gesture on the card.
- **Reduced motion:** The card does not follow the pointer; the swipe and the button still dismiss it.
