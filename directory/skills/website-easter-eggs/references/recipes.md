# Opt-in website easter-egg examples

These illustrative examples are for marketing websites, landing pages and portfolios whose owners explicitly opted in. Adapt them to the site's existing configuration and components. Keep the opt-in disabled by default; do not add an opt-in setting on a site whose owner has not approved the feature.

## Opt-in flag

Derive one boolean from the site's existing configuration and use it in every recipe. Only the exact value `true` enables an egg:

```js
export function easterEggsEnabled(siteConfig) {
  return siteConfig.easterEggs === true;
}
```

## Konami code

Use one listener, attached only after opt-in. The listener ignores typing, modifiers and repeats, and never cancels normal keyboard behavior:

```jsx
import { useEffect } from "react";

const SEQUENCE = [
  "ArrowUp", "ArrowUp", "ArrowDown", "ArrowDown",
  "ArrowLeft", "ArrowRight", "ArrowLeft", "ArrowRight", "b", "a",
];

export function useKonami(onUnlock, optedIn) {
  useEffect(() => {
    if (optedIn !== true) return undefined;

    let position = 0;
    const onKeyDown = (event) => {
      const path = event.composedPath?.() ?? [event.target];
      const typing = path.some((node) =>
        node instanceof HTMLElement &&
        (node.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(node.tagName))
      );
      if (
        typing || event.repeat || event.isComposing ||
        event.ctrlKey || event.altKey || event.metaKey || event.shiftKey
      ) return;

      const key = event.key.length === 1 ? event.key.toLowerCase() : event.key;
      position = key === SEQUENCE[position] ? position + 1 : (key === SEQUENCE[0] ? 1 : 0);
      if (position === SEQUENCE.length) {
        position = 0;
        onUnlock();
      }
    };

    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [onUnlock, optedIn]);
}
```

Render the result as text or through a mounted `aria-live="polite"` region. Keep the effect still under reduced motion, and provide Escape or a visible close control if it covers content.

## Logo secret

Preserve the expected single-click home navigation. Count only rapid clicks for the secret and stop counting during a cool-down:

```jsx
import { useRef, useState } from "react";

export function LogoLink({ Link, optedIn }) {
  const clicks = useRef([]);
  const coolUntil = useRef(0);
  const [revealed, setRevealed] = useState(false);

  function onClick() {
    if (optedIn !== true) return;
    const now = performance.now();
    if (now < coolUntil.current) return;
    clicks.current = [...clicks.current.filter((time) => now - time < 1500), now];
    if (clicks.current.length >= 5) {
      clicks.current = [];
      coolUntil.current = now + 5000;
      setRevealed(true);
    }
  }

  return (
    <span>
      <Link href="/" onClick={onClick}><img src="/logo.svg" alt="Acme home" /></Link>
      <span role="status" aria-live="polite">{revealed ? "Hello from the team." : ""}</span>
    </span>
  );
}
```

Use the site's own link component. Do not call `preventDefault`; a single click must still navigate home. If each click loads a new document and resets the count, put the secret on a separate non-navigation control or omit it.

## Console greeting

Print one short, public-facing message once per page, only after opt-in. Never include stack details, paths, build numbers, keys or visitor data, and never log it from an error handler:

```js
export function greetConsole(optedIn) {
  if (optedIn !== true) return;
  console.info("Hi there. Curious how this site is made? We are hiring.");
}
```

## Seasonal theme

Require an explicit start and end date. The start is inclusive and the end is exclusive. Keep theme application local to the already-loaded site and remove seasonal code after the window ends:

```js
export function applySeasonalTheme({ optedIn, now, start, end, applyTheme }) {
  if (optedIn !== true || now < start || now >= end) return;
  applyTheme(document.documentElement);
}
```

Supply valid `Date` values and an app-owned theme function. The theme must never block rendering or hide controls; provide a still variant for reduced motion.

## Motion on an opted-in site

Motion is appropriate only when the website opted in and CSS cannot meet the need. Use `m` with lazy features under `<MotionConfig reducedMotion="user">`; do not load remote executable scripts at runtime. Motion must already be an approved dependency of the site:

```jsx
import { LazyMotion, MotionConfig, m } from "motion/react";

const loadFeatures = () =>
  import("motion/react").then(({ domAnimation }) => domAnimation);

export function App({ children, optedIn }) {
  if (optedIn !== true) return children;
  return (
    <MotionConfig reducedMotion="user">
      <LazyMotion features={loadFeatures} strict>{children}</LazyMotion>
    </MotionConfig>
  );
}

export function RevealCard({ children, optedIn }) {
  if (optedIn !== true) return <div>{children}</div>;
  return (
    <m.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.2 }}
    >
      {children}
    </m.div>
  );
}
```

Keep the flag check on the feature's rendering path. With opt-in disabled, content remains visible and the animation is not used. Animate opacity and transform values only; never hide content by default.
