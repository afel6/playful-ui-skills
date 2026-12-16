# Easter egg recipes

## Contents

- [Opt-in flag](#opt-in-flag)
- [Konami code](#konami-code)
- [Logo secret](#logo-secret)
- [Console greeting](#console-greeting)
- [Seasonal theme](#seasonal-theme)
- [Motion on an opted-in site](#motion-on-an-opted-in-site)

These recipes are for marketing websites, landing pages and portfolios that opted in. Each one checks an explicit flag first. Copy the guards module (its guards.mjs) from playful-ui-skills:playful-ui into your project.

## Opt-in flag

```js
// easter-eggs-flag.js
import { siteConfig } from "./site-config.js";

export const EASTER_EGGS_ENABLED = siteConfig.easterEggs === true;
```

- Only the value `true` turns eggs on. Every recipe below reads this constant.

## Konami code

```jsx
import { useEffect } from "react";
import { createKonamiListener } from "./guards.mjs";
import { EASTER_EGGS_ENABLED } from "./easter-eggs-flag.js";

export function useKonami(onUnlock) {
  useEffect(() => {
    const unsubscribe = createKonamiListener({
      optedIn: EASTER_EGGS_ENABLED,
      onUnlock,
      target: window,
    });
    return unsubscribe;
  }, [onUnlock]);
}
```

```jsx
import { useCallback, useState } from "react";
import { useKonami } from "./use-konami.js";

export function KonamiNote() {
  const [unlocked, setUnlocked] = useState(false);
  const onUnlock = useCallback(() => setUnlocked(true), []);
  useKonami(onUnlock);

  return (
    <p role="status" aria-live="polite">
      {unlocked ? "You found the secret. Thanks for poking around." : ""}
    </p>
  );
}
```

- The unlocked effect announces itself with visible text or an aria-live message.
- Never flash more than three times per second (WCAG 2.3.1).
- The listener ignores typing in fields and never blocks default key behavior.

## Logo secret

```jsx
import { useRef, useState } from "react";
import { EASTER_EGGS_ENABLED } from "./easter-eggs-flag.js";

const CLICKS_NEEDED = 5;
const CLICK_WINDOW_MS = 1500;
const COOLDOWN_MS = 5000;

export function LogoLink({ Link }) {
  const clicks = useRef([]);
  const coolUntil = useRef(0);
  const [revealed, setRevealed] = useState(false);

  function onClick() {
    if (!EASTER_EGGS_ENABLED) return;
    const now = performance.now();
    if (now < coolUntil.current) return;
    clicks.current = [...clicks.current.filter((t) => now - t < CLICK_WINDOW_MS), now];
    if (clicks.current.length >= CLICKS_NEEDED) {
      clicks.current = [];
      coolUntil.current = now + COOLDOWN_MS;
      setRevealed(true);
    }
  }

  return (
    <span className="logo-wrap">
      <Link href="/" onClick={onClick}>
        <img src="/logo.svg" alt="Acme home" />
      </Link>
      <span role="status" aria-live="polite">{revealed ? "Hello from the team." : ""}</span>
    </span>
  );
}
```

- Pass the router's own link as `Link`: it keeps the page, so the count survives, and a single click still goes home (no preventDefault).
- The rapid-click count is separate; spam settles through the cool-down.
- Keyboard and screen-reader users get the normal link, and the reveal is text. The live region is mounted empty and only its text changes, so screen readers announce the reveal.
- On a site without client-side routing every click loads a new document and the count starts over, so put the secret on a mark that is not the home link (for example the footer logo as a button that reveals credits) or skip it.

## Console greeting

```js
import { EASTER_EGGS_ENABLED } from "./easter-eggs-flag.js";

let greeted = false;

export function greetConsole() {
  if (!EASTER_EGGS_ENABLED || greeted) return;
  greeted = true;
  console.info("Hi there. Curious how this site is made? We are hiring.");
}
```

- Call it once at app start. Keep it short, with no stack traces, internal details or user data.
- Never call it from an error handler or from a logging wrapper that feeds error logs.

## Seasonal theme

```js
export function isInSeason(now, { start, end }) {
  if (!(start instanceof Date) || !(end instanceof Date)) {
    throw new TypeError("start and end must be Date objects");
  }
  if (!(start.getTime() < end.getTime())) {
    throw new RangeError("start must be before end");
  }
  return now.getTime() >= start.getTime() && now.getTime() < end.getTime();
}
```

```js
import { EASTER_EGGS_ENABLED } from "./easter-eggs-flag.js";
import { isInSeason } from "./is-in-season.js";

const SEASON = {
  start: new Date("2026-12-01T00:00:00Z"),
  end: new Date("2027-01-02T00:00:00Z"),
};

export async function applySeasonalTheme() {
  if (!EASTER_EGGS_ENABLED || !isInSeason(new Date(), SEASON)) return;
  const theme = await import("./winter-theme.js");
  theme.apply(document.documentElement);
}
```

- Start is inclusive and end is exclusive; both are required.
- Load the theme after first paint with `applySeasonalTheme().catch(reportError)`, so a failed import is reported and the page stays as it is; it must never block rendering or hide controls.
- Delete the theme and this code after the season ends. The date check is the safety net, not the cleanup.

## Motion on an opted-in site

Motion is used only by this skill. Its own agent skill may be named for its docs; this plugin installs nothing for it. The features file `motion-features.js` holds one line: `export { domAnimation as default } from "motion/react";`

`motion-features.js` holds the feature bundle that `LazyMotion` loads on demand:

```js
// motion-features.js
import { domAnimation } from "motion/react";

export default domAnimation;
```

```jsx
import { LazyMotion, MotionConfig, m } from "motion/react";
import { EASTER_EGGS_ENABLED } from "./easter-eggs-flag.js";

const loadFeatures = () => import("./motion-features.js").then((mod) => mod.default);

export function App({ children }) {
  if (!EASTER_EGGS_ENABLED) return children;
  return (
    <MotionConfig reducedMotion="user">
      <LazyMotion features={loadFeatures} strict>
        {children}
      </LazyMotion>
    </MotionConfig>
  );
}

export function RevealCard({ children }) {
  if (!EASTER_EGGS_ENABLED) return <div>{children}</div>;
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

- With the flag off, `App` returns its children as they are and `RevealCard` a plain `div` (an `m.div` outside `LazyMotion` would keep its `initial` styles and stay hidden), so the features file is never fetched; only the `m`, `LazyMotion` and `MotionConfig` code of the static import stays in the bundle.
- Use the `m` component with lazy features, never the full `motion` component.
- Animate opacity, x, y and scale only.
