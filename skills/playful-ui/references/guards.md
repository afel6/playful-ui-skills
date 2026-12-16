# Guards

## Contents
- [Use in an app](#use-in-an-app)
- [prefersReducedMotion and shouldCelebrate](#prefersreducedmotion-and-shouldcelebrate)
- [isValidMilestone](#isvalidmilestone)
- [createConfettiGate](#createconfettigate)
- [lottieController](#lottiecontroller)
- [createKonamiListener](#createkonamilistener)
- [AutoAnimate list](#autoanimate-list)
- [Scroll-driven reveal](#scroll-driven-reveal)
- [Page transitions](#page-transitions)
- [Swipe to dismiss](#swipe-to-dismiss)
- [Verified versions](#verified-versions)

`references/guards.mjs` holds the tested rules that keep play safe. It has no dependencies and no side effects of its own: the DOM, the clock and storage are passed in.

## Use in an app

Copy `references/guards.mjs` into the app's source and import from the copy. Exports: `prefersReducedMotion`, `isValidMilestone`, `shouldCelebrate`, `createConfettiGate`, `lottieController`, `createKonamiListener`, and the defaults `DEFAULT_MIN_INTERVAL_MS` (30000), `DEFAULT_MAX_PER_SESSION` (3) and `DEFAULT_MAX_BURST_MS` (3000).

The milestone a server announces arrives as `meta.milestone_unlocked`; see playful-ui-skills:fastapi-milestones for how the backend produces and validates it.

## prefersReducedMotion and shouldCelebrate

`prefersReducedMotion(win)` returns true only when `win.matchMedia("(prefers-reduced-motion: reduce)").matches` is true. A missing window, or one without `matchMedia`, gives false.

`shouldCelebrate(milestone, { reducedMotion, seen })` returns false when the milestone is invalid, its `celebrate` is not exactly true, `seen` holds its key (`seen` is a Set of dedupe keys, or anything with `has`; null or undefined means none seen), or `reducedMotion` is truthy; otherwise true.

```js
import { prefersReducedMotion, shouldCelebrate } from "./guards.mjs";

const reduced = prefersReducedMotion(window);
const ok = shouldCelebrate(milestone, { reducedMotion: reduced, seen: new Set(seenKeys) });
```

## isValidMilestone

Returns true for a plain object with exactly the keys `id`, `kind`, `dedupe_key`, `occurred_at` and `celebrate`.
- `id` is a string of lowercase letters, digits and hyphens, 1 to 64 characters, starting with a letter or digit.
- `kind` is one of `first-run-complete`, `setup-complete`, `goal-reached`, `streak`, `custom`.
- `dedupe_key` is 1 to 128 characters from letters, digits, colon, underscore and hyphen.
- `occurred_at` is a real UTC time in the form `YYYY-MM-DDTHH:MM:SS` with an optional fraction of 1 to 6 digits and a final `Z`.
- `celebrate` is a boolean; 1, 0, "true" and null all fail.

No value is coerced, and a trailing newline anywhere fails.

## createConfettiGate

`createConfettiGate({ fire, storage, now, win, minIntervalMs, maxPerSession, maxBurstMs })` returns `{ tryCelebrate(milestone) }`.

Defaults: `minIntervalMs` 30000, `maxPerSession` 3, `maxBurstMs` 3000, `now` is `performance.now`.

Made-time errors: `fire` not a function, `win` without `addEventListener`, `removeEventListener`, `setTimeout` or `clearTimeout`, or a non-function `now` throw TypeError. `maxBurstMs` must be above 0 and below 5000, `minIntervalMs` a finite number from 0, `maxPerSession` an integer from 1; otherwise RangeError.

`tryCelebrate` returns `{ fired: false, reason }` with the first matching reason in this order: `invalid`, `not-celebrate`, `reduced-motion`, `seen`, `rate-limited`, `session-cap`. Refused calls record nothing. The first celebration on a new gate is never rate-limited.

Otherwise it calls `fire(options)` once, with `options.disableForReducedMotion === true`, records the key (in memory, and in storage under `playful-ui:seen-milestones` as a JSON array), listens for Escape on `win` and sets a timer of `maxBurstMs`. It returns `{ fired: true, dismiss }`.

`fire` may return a stop function, a promise of one, or nothing. The burst ends once, by `dismiss()`, Escape or the timer; the listener and timer are removed and stop runs once, even when the promise resolves later. Escape never has its default action or propagation stopped. If `fire` throws, the error propagates and nothing is recorded; if it returns a rejected promise, the burst ends and the error goes to `win.reportError` when present. A storage that throws, or holds data that is not a JSON array, falls back to memory only.

```jsx
import { useEffect, useState } from "react";
import { createConfettiGate, isValidMilestone } from "./guards.mjs";

const fire = (options) =>
  import("canvas-confetti").then(({ default: confetti }) => {
    confetti({ particleCount: 80, spread: 70, ...options, disableForReducedMotion: true });
    return () => confetti.reset();
  });

const MILESTONE_TEXT = {
  "first-run-complete": "First run complete",
  "setup-complete": "Setup complete",
  "goal-reached": "Goal reached",
  streak: "Streak kept",
  custom: "Milestone reached",
};

function readStorage() {
  try {
    return window.localStorage;
  } catch {
    return undefined; // storage blocked (private mode): the gate keeps seen keys in memory
  }
}

// One gate per page, made on first use, so the cap and the interval hold for the whole session.
let gate;
function getGate() {
  gate ??= createConfettiGate({
    fire,
    storage: readStorage(),
    now: () => performance.now(),
    win: window,
  });
  return gate;
}

export function MilestoneNotice({ response }) {
  const [text, setText] = useState("");

  useEffect(() => {
    const milestone = response.meta?.milestone_unlocked;
    if (!isValidMilestone(milestone)) return;
    setText(MILESTONE_TEXT[milestone.kind]);
    getGate().tryCelebrate(milestone);
  }, [response]);

  return <p aria-live="polite">{text}</p>;
}
```

The text line renders whether or not the burst fires: the burst never carries the message alone.

## lottieController

`lottieController(player, { win, observe, maxLoops, staticFrame, onFallback })` returns `{ destroy }`.

Defaults: `maxLoops` 3 (allowed 1 to 3, an integer; otherwise RangeError), `staticFrame` 0. The player needs `play`, `pause`, `setFrame`, `addEventListener` and `removeEventListener`; `observe` and `onFallback` must be functions; otherwise TypeError.

It listens to the player events `loop`, `load` and `loadError`. "Freeze" means `pause()` then `setFrame(staticFrame)`.
- On creation it freezes if reduced motion is on, then calls `observe(onVisible)` once; `observe` may return an unobserve function.
- `onVisible(false)` pauses; `onVisible(true)` plays only while loops remain and motion is allowed.
- Each `loop` event counts one loop; reaching `maxLoops` freezes.
- `load` starts playback when the player is on screen, motion is allowed and loops remain (dotLottie's `play()` does nothing before the animation has loaded), and freezes when motion is reduced or the loops are spent.
- `loadError` calls `onFallback()`.
- When `win.matchMedia` offers a listenable query, a change to reduce freezes, and a change back plays if visible and loops remain.
- `destroy()` removes every listener it added and calls the unobserve function; later events do nothing, and a second call is harmless.

Self-host the runtime file: copy `dist/dotlottie-player.wasm` from the package into `public/wasm/`, and preload it.

```html
<link rel="preload" href="/wasm/dotlottie-player.wasm" as="fetch" type="application/wasm" crossorigin>
```

```jsx
import { useEffect, useRef, useState } from "react";
import { lottieController } from "./guards.mjs";

export function LottieHero({ src, fallbackSrc, fallbackAlt }) {
  const canvasRef = useRef(null);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    setFailed(false); // a new src shows the canvas again; it stays mounted, so the ref below is never null
    let cancelled = false;
    let player;
    let controller;
    const canvas = canvasRef.current;
    const observe = (onVisible) => {
      const io = new IntersectionObserver(([entry]) => onVisible(entry.isIntersecting));
      io.observe(canvas);
      return () => io.disconnect();
    };
    import("@lottiefiles/dotlottie-web")
      .then(({ DotLottie }) => {
        if (cancelled) return;
        DotLottie.setWasmUrl("/wasm/dotlottie-player.wasm");
        player = new DotLottie({ canvas, src, autoplay: false, loop: true });
        controller = lottieController(player, {
          win: window,
          observe,
          onFallback: () => setFailed(true),
        });
      })
      .catch((error) => {
        // The module or the player failed to start: show the still image and report the error.
        if (!cancelled) setFailed(true);
        reportError(error);
      });
    return () => {
      cancelled = true;
      controller?.destroy();
      player?.destroy();
    };
  }, [src]);

  return (
    <>
      <canvas ref={canvasRef} hidden={failed} aria-hidden="true" />
      {failed && <img src={fallbackSrc} alt={fallbackAlt} />}
    </>
  );
}
```

The fallback hides the canvas and shows a static image that carries its own alt text; the canvas stays mounted, so the player for the next `src` always gets it. The animation is decoration and is hidden from assistive technology.

## createKonamiListener

`createKonamiListener({ optedIn, onUnlock, target })` returns an unsubscribe function. Only playful-ui-skills:website-easter-eggs uses it, and only on websites that opted in.

- Unless `optedIn` is exactly true, nothing is attached and the returned function does nothing.
- With `optedIn: true`, `onUnlock` must be a function and `target` must offer `addEventListener` and `removeEventListener`; otherwise TypeError. One keydown listener is added.
- The sequence is ArrowUp, ArrowUp, ArrowDown, ArrowDown, ArrowLeft, ArrowRight, ArrowLeft, ArrowRight, b, a. Letters ignore case; arrow names match exactly.
- Ignored without resetting progress: repeated keys, composition, any Ctrl, Alt or Meta chord, Shift, CapsLock, events with no key, and events whose origin is an input, textarea, select or editable element.
- A wrong key resets progress to 0, except ArrowUp, which restarts at step 1.
- A completed sequence calls `onUnlock()` once and starts over. The listener never prevents the default action or stops propagation.

For the hook that wires it into a component, see the Konami recipe of playful-ui-skills:website-easter-eggs.

## AutoAnimate list

Decision tree step 3: one hook on the parent animates children that are added, removed or reordered. AutoAnimate turns itself off when the user asks for reduced motion; the browser test checks that no animation runs then.

```jsx
import { useAutoAnimate } from "@formkit/auto-animate/react";

export function TaskList({ items }) {
  const [listRef] = useAutoAnimate({ duration: 150 });
  return (
    <ul ref={listRef}>
      {items.map((item) => (
        <li key={item.id}>{item.label}</li>
      ))}
    </ul>
  );
}
```

## Scroll-driven reveal

A section fades and rises a few pixels as it enters the viewport, on the CSS scroll timeline, with no scroll listener. The content is fully visible without the rule, so a browser without scroll timelines, or a user who asks for reduced motion, sees it still and complete.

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

- Put `animation-timeline` after the `animation` shorthand: the shorthand resets it.
- Never start content hidden in plain CSS and reveal it with script; the reveal only adds motion.

## Page transitions

Decision tree step 2. `swapView` wraps a same-document view swap; under reduced motion, or without the API, it updates the DOM directly and returns `null`.

```js
// swap-view.js
const REDUCED_MOTION = "(prefers-reduced-motion: reduce)";

export function swapView(update, { doc = document, win = window } = {}) {
  const reduced = win.matchMedia?.(REDUCED_MOTION).matches === true;
  if (reduced || typeof doc.startViewTransition !== "function") {
    update();
    return null;
  }
  return doc.startViewTransition(update);
}
```

For a multi-page site, opt both pages in to the cross-document transition:

```css
@media (prefers-reduced-motion: no-preference) {
  @view-transition {
    navigation: auto;
  }
}
```

- After the swap, move focus to the new view's main heading; the transition carries no meaning on its own.
- Keep the default cross-fade or a short shared-element morph; never chain transitions.

## Swipe to dismiss

The card follows the pointer and is dismissed past 80 px. A swipe is never the only way: render a visible Dismiss button that does the same (WCAG 2.5.7). Give the card `touch-action: pan-y` so vertical scrolling still works.

```js
// swipe.js
const DISMISS_PX = 80;
const REDUCED_MOTION = "(prefers-reduced-motion: reduce)";

export function swipeToDismiss(el, { onDismiss, win = window }) {
  let startX = null;
  const reduced = () => win.matchMedia?.(REDUCED_MOTION).matches === true;
  const reset = () => {
    startX = null;
    el.style.transform = "";
  };
  const down = (event) => {
    startX = event.clientX;
    el.setPointerCapture?.(event.pointerId);
  };
  const move = (event) => {
    if (startX === null || reduced()) return;
    el.style.transform = `translateX(${event.clientX - startX}px)`;
  };
  const up = (event) => {
    if (startX === null) return;
    const dx = event.clientX - startX;
    reset();
    if (Math.abs(dx) >= DISMISS_PX) onDismiss();
  };
  el.addEventListener("pointerdown", down);
  el.addEventListener("pointermove", move);
  el.addEventListener("pointerup", up);
  el.addEventListener("pointercancel", reset);
  return () => {
    el.removeEventListener("pointerdown", down);
    el.removeEventListener("pointermove", move);
    el.removeEventListener("pointerup", up);
    el.removeEventListener("pointercancel", reset);
  };
}
```

- Under reduced motion the card stays still while the pointer moves; the swipe and the button still dismiss it.
- A cancelled pointer (a scroll took over) resets the card and never dismisses.

## Verified versions

CI also runs the recipes in this file, in the recipe file of playful-ui-skills:website-easter-eggs and in the snippet file of playful-ui-skills:professional-microinteractions against pinned libraries in a headless Chromium: canvas-confetti 1.9.4, @lottiefiles/dotlottie-web 0.83.2, motion 15.0.3, @formkit/auto-animate 0.11.0 and React 19.3.1. Those checks assert the DOM and computed styles; they take no screenshots.


The guards were checked against @lottiefiles/dotlottie-web 0.83.2 (methods `play`, `pause`, `setFrame`, `addEventListener`, `removeEventListener`; events `loop`, `load`, `loadError`) and canvas-confetti 1.9.4, whose default canvas ignores pointer events and whose `confetti.reset()` clears it.

The shared milestone fixtures are judged the same way by this module and by the milestone checker of playful-ui-skills:fastapi-milestones.
