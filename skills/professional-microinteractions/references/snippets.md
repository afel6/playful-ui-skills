# Professional microinteraction snippets

## Contents

- [Press and hover feedback](#press-and-hover-feedback)
- [Visible focus ring](#visible-focus-ring)
- [Copy to clipboard confirmation](#copy-to-clipboard-confirmation)
- [Toggle saved confirmation](#toggle-saved-confirmation)
- [Autosave status](#autosave-status)
- [Skeleton placeholders](#skeleton-placeholders)
- [Error cue](#error-cue)
- [Toast notification](#toast-notification)
- [Haptic tap](#haptic-tap)
- [Reduced-motion block](#reduced-motion-block)
- [Dashboards and dense tables](#dashboards-and-dense-tables)

Every snippet here serves a task: it confirms an action, shows state or points at a mistake. None celebrates and none jokes. Pair it with the guidance in playful-ui-skills:professional-microinteractions.

## Press and hover feedback

```css
.btn {
  transition: transform 120ms ease-out, opacity 120ms ease-out;
}

@media (hover: hover) {
  .btn:hover {
    opacity: 0.9;
  }
}

.btn:active {
  transform: scale(0.97);
}
```

- Keep each transition between 100 and 200 ms, and never past 500 ms.
- Animate transform and opacity only, and name the properties in the list.
- Gate hover behind `(hover: hover)` so touch screens do not get stuck states.

## Visible focus ring

```css
:focus-visible {
  outline: 2px solid currentColor;
  outline-offset: 2px;
}
```

- The ring appears at once. It needs no animation.
- Use `:focus-visible` so mouse clicks stay quiet and keyboard users always see where they are.

## Copy to clipboard confirmation

```jsx
import { useEffect, useRef, useState } from "react";

const RESET_MS = 2000;
const COPY_ERROR = "Copy failed. Select the link and copy it manually.";

export function CopyLink({ url }) {
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const timer = useRef(null);
  const latest = useRef(0);

  useEffect(() => () => clearTimeout(timer.current), []);

  async function copy() {
    const attempt = ++latest.current;
    clearTimeout(timer.current);
    let copied = true;
    try {
      await navigator.clipboard.writeText(url);
    } catch {
      copied = false; // the alert below tells the user what to do instead
    }
    if (attempt !== latest.current) return; // a newer click owns the messages
    setMessage(copied ? "Copied" : "");
    setError(copied ? "" : COPY_ERROR);
    if (copied) timer.current = setTimeout(() => setMessage(""), RESET_MS);
  }

  return (
    <>
      <button type="button" className="btn" onClick={copy}>
        Copy link
      </button>
      <span role="status" aria-live="polite">{message}</span>
      <span role="alert">{error}</span>
    </>
  );
}
```

- Say "Copied" in text inside a status region; a color change alone is not enough.
- A rejected write clears "Copied" and never claims success: its failure text goes to an alert region, mounted from the start, and stays until the next copy answers.
- Clear the timer on unmount and before each new copy; a reply from an older click never overwrites a newer one.

## Toggle saved confirmation

```jsx
import { useEffect, useRef, useState } from "react";

const SAVED_CLEAR_MS = 2000;
const SAVE_ERROR = "Setting not saved. Try again.";

export function NotifyToggle({ initial, save }) {
  const [on, setOn] = useState(initial);
  const [status, setStatus] = useState("");
  const [error, setError] = useState("");
  const latest = useRef(0);
  const saved = useRef(initial); // the last value a save confirmed
  const queue = useRef(Promise.resolve());
  const timer = useRef(null);

  useEffect(() => () => clearTimeout(timer.current), []);

  function showResult(ok) {
    clearTimeout(timer.current); // an older timer never wipes a newer message
    setStatus(ok ? "Setting saved" : "");
    setError(ok ? "" : SAVE_ERROR);
    if (ok) timer.current = setTimeout(() => setStatus(""), SAVED_CLEAR_MS);
  }

  async function flip() {
    const next = !on;
    const request = ++latest.current;
    setOn(next);
    // One save at a time, in click order, so replies never arrive out of order.
    const run = queue.current.then(() => save(next));
    queue.current = run.catch(() => {}); // the chain only orders saves; this flip's catch below handles its error
    try {
      await run;
      saved.current = next;
      if (request !== latest.current) return; // a newer flip owns the messages now
      showResult(true);
    } catch {
      if (request !== latest.current) return; // a newer flip owns the switch now
      setOn(saved.current);
      showResult(false);
    }
  }

  return (
    <>
      <button type="button" role="switch" aria-checked={on} onClick={flip}>
        Email notifications
      </button>
      <span role="status" aria-live="polite">{status}</span>
      <span role="alert">{error}</span>
    </>
  );
}
```

- The switch moves at once; saves run one at a time in click order, and the latest save is confirmed, or the last saved value is restored and the alert says so.
- "Setting saved" clears from the status region after 2 s. The failure text goes to an alert region, mounted from the start, and stays until the next save answers, so its next step is not lost. Each result clears the pending timer, and so does unmounting.

## Autosave status

```jsx
export function SaveStatus({ state }) {
  return (
    <>
      <p role="status" aria-live="polite" className="save-status">
        {state === "saved" && (
          <svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true">
            <path d="M2 6.5l2.5 2.5L10 3.5" fill="none" stroke="currentColor" strokeWidth="1.5" />
          </svg>
        )}
        {state === "saving" && "Saving"}
        {state === "saved" && "Saved"}
      </p>
      <p role="alert" className="save-error">
        {state === "error" && "Not saved. Check your connection and edit again to retry."}
      </p>
    </>
  );
}
```

- The text carries the meaning; the check icon is hidden from assistive technology.
- On error the status line empties and the alert region below it, mounted from the start, shows the error with the next step.

## Skeleton placeholders

```css
.skeleton {
  background: #e4e4e7;
  border-radius: 4px;
  animation: skeleton-pulse 700ms ease-in-out 6 alternate;
}

.visually-hidden {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip-path: inset(50%);
  white-space: nowrap;
}

@keyframes skeleton-pulse {
  from { opacity: 1; }
  to { opacity: 0.55; }
}
```

```jsx
export function ProjectList({ projects, pending }) {
  return (
    <>
      <span role="status" aria-live="polite" className="visually-hidden">{pending ? "Loading projects" : ""}</span>
      <div aria-busy={pending ? "true" : "false"}>
        {pending ? (
          <div className="row skeleton" style={{ height: 48 }} aria-hidden="true" />
        ) : (
          projects.map((p) => <div className="row" key={p.id}>{p.name}</div>)
        )}
      </div>
    </>
  );
}
```

- The status line stays mounted outside the busy list and only its text changes, so screen readers announce the load.
- The pulse ends after 4.2 s; a wait longer than that shows progress text instead.
- Match the final layout so nothing jumps when data arrives.
- Render the skeleton only while the request is pending, with no artificial delay.
- Shimmer with opacity or transform only. The reduced-motion block below turns it off.

## Error cue

```css
.field-group.has-error {
  animation: field-shake 100ms ease-in-out 3 alternate;
}

@keyframes field-shake {
  from { transform: translateX(-4px); }
  to { transform: translateX(4px); }
}
```

```jsx
export function EmailField({ error }) {
  return (
    <div className={error ? "field-group has-error" : "field-group"}>
      <label htmlFor="email">Email</label>
      <input id="email" type="email" aria-invalid={Boolean(error)} aria-describedby={error ? "email-error" : undefined} />
      {error && (
        <p id="email-error" role="alert">
          Enter an address like name@example.com.
        </p>
      )}
    </div>
  );
}
```

- Shake for about 300 ms at most, horizontally, on the field group only.
- Always show recovery copy that says what to fix; the text is the cue, the motion is optional.

## Toast notification

Confirms a finished action whose result is not on screen ("Report exported"). One toast at a time: a newer one replaces the older one. The `role="status"` region stays mounted so each message is announced; the toast leaves after 5 s and always has a Dismiss button.

```jsx
import { useCallback, useEffect, useRef, useState } from "react";

const TOAST_MS = 5000;

export function useToast() {
  const [message, setMessage] = useState("");
  const timer = useRef(null);

  useEffect(() => () => clearTimeout(timer.current), []);

  const dismiss = useCallback(() => {
    clearTimeout(timer.current);
    setMessage("");
  }, []);

  const show = useCallback((text) => {
    clearTimeout(timer.current); // a newer toast replaces the older one and restarts the clock
    setMessage(text);
    timer.current = setTimeout(() => setMessage(""), TOAST_MS);
  }, []);

  return { message, show, dismiss };
}

export function Toast({ message, onDismiss }) {
  return (
    <div className="toast-region" role="status" aria-live="polite">
      {message && (
        <div className="toast">
          <span>{message}</span>
          <button type="button" className="btn" onClick={onDismiss}>
            Dismiss
          </button>
        </div>
      )}
    </div>
  );
}
```

```css
.toast {
  animation: toast-in 160ms ease-out;
}

@keyframes toast-in {
  from {
    opacity: 0;
    transform: translateY(8px);
  }
}

@media (prefers-reduced-motion: reduce) {
  .toast {
    animation: none;
  }
}
```

- Never put an error that needs action, or the only copy of important information, in a toast: it leaves by itself. Errors stay inline (see the error cue).
- Place the region with your layout; it holds one toast and never stacks them.

## Haptic tap

A 10 ms vibration that confirms a tap, behind a user setting that is off by default.

```js
const TAP_MS = 10;

// Call it from a click or tap handler, and only when the user turned haptics on in settings.
export function hapticTap({ enabled, nav = globalThis.navigator }) {
  if (!enabled || typeof nav?.vibrate !== "function") return false;
  return nav.vibrate(TAP_MS);
}
```

- Platform limits: the Vibration API works in Android browsers. iOS Safari has no `navigator.vibrate`, desktop hardware cannot vibrate, and Chromium ignores a call made before the user has interacted with the page. The helper returns `false` when the API is missing.
- Never the only feedback: pair it with a visible or announced change, because some users cannot feel it.
- The reduced-motion query does not cover vibration; the off-by-default setting does.

## Reduced-motion block

```css
@media (prefers-reduced-motion: reduce) {
  .btn {
    transition: opacity 120ms ease-out;
  }

  .btn:active {
    transform: none;
    opacity: 0.8;
  }

  .skeleton {
    animation: none;
  }

  .field-group.has-error {
    animation: none;
  }
}
```

- Movement becomes an instant change or an opacity fade. The error text stays, so nothing is lost.

## Dashboards and dense tables

- No screen-entry animations on dashboards, and no row motion in dense tables; data should be readable the moment it loads.
- Keep interactions responsive: INP at or below 200 ms (research report, L457).
