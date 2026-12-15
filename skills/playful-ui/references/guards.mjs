// Guards for playful UI: one dependency-free ES module. DOM, time and storage are injected, so every rule is testable.
// Contents:
// - prefersReducedMotion: reads the user's reduced-motion setting
// - isValidMilestone: the meta.milestone_unlocked contract of playful-ui-skills:fastapi-milestones
// - shouldCelebrate: valid, celebrate true, unseen key and motion allowed
// - createConfettiGate: earned, rate-limited, dismissible confetti (Escape, auto-end below 5 s)
// - lottieController: stops dotLottie after 3 loops, off-screen and under reduced motion, with a static fallback
// - createKonamiListener: opted-in websites only; never touches typing, shortcuts or default actions
// Checked against @lottiefiles/dotlottie-web 0.83.2 and canvas-confetti 1.9.4.

export const DEFAULT_MIN_INTERVAL_MS = 30000;
export const DEFAULT_MAX_PER_SESSION = 3;
export const DEFAULT_MAX_BURST_MS = 3000;

const REDUCED_MOTION_QUERY = "(prefers-reduced-motion: reduce)";
const AUTOPLAY_LIMIT_MS = 5000; // WCAG 2.2.2: motion that runs past 5 s needs a pause control
const DEFAULT_MAX_LOOPS = 3;
const MAX_LOOPS_LIMIT = 3; // research report L650: freeze after 2-3 loops
const DEFAULT_STATIC_FRAME = 0;
const SEEN_STORAGE_KEY = "playful-ui:seen-milestones";
const ESCAPE_LISTENER_OPTIONS = { capture: true };

const MILESTONE_KEYS = ["celebrate", "dedupe_key", "id", "kind", "occurred_at"]; // sorted
const MILESTONE_KINDS = new Set(["first-run-complete", "setup-complete", "goal-reached", "streak", "custom"]);
const ID_PATTERN = /^[a-z0-9][a-z0-9-]{0,63}$/;
const DEDUPE_KEY_PATTERN = /^[A-Za-z0-9:_-]{1,128}$/;
const OCCURRED_AT_PATTERN = /^([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{2}):([0-9]{2}):([0-9]{2})(\.[0-9]{1,6})?Z$/;
const LAST_HOUR = 23;
const LAST_MINUTE = 59;
const LAST_SECOND = 59;
const THIRTY_DAY_MONTHS = new Set([4, 6, 9, 11]);

const KONAMI_SEQUENCE = ["ArrowUp", "ArrowUp", "ArrowDown", "ArrowDown", "ArrowLeft", "ArrowRight",
  "ArrowLeft", "ArrowRight", "b", "a"];
const MODIFIER_ONLY_KEYS = new Set(["Shift", "CapsLock"]);
const EDITABLE_TAGS = new Set(["INPUT", "TEXTAREA", "SELECT"]);

const hasMethods = (value, names) => value != null && names.every((name) => typeof value[name] === "function");
const isPlainObject = (value) => typeof value === "object" && value !== null && !Array.isArray(value);
const fullMatch = (pattern, value) => typeof value === "string" && pattern.test(value);
const defaultNow = () => globalThis.performance.now();

export function prefersReducedMotion(win) {
  if (typeof win?.matchMedia !== "function") return false;
  return win.matchMedia(REDUCED_MOTION_QUERY)?.matches === true;
}

const isLeapYear = (year) => (year % 4 === 0 && year % 100 !== 0) || year % 400 === 0;

function daysInMonth(year, month) {
  if (month === 2) return isLeapYear(year) ? 29 : 28;
  return THIRTY_DAY_MONTHS.has(month) ? 30 : 31;
}

function isCalendarTime(value) {
  const match = typeof value === "string" ? OCCURRED_AT_PATTERN.exec(value) : null;
  if (!match) return false;
  const [year, month, day, hour, minute, second] = match.slice(1, 7).map(Number);
  return year >= 1 && month >= 1 && month <= 12 && day >= 1 && day <= daysInMonth(year, month)
    && hour <= LAST_HOUR && minute <= LAST_MINUTE && second <= LAST_SECOND;
}

export function isValidMilestone(m) {
  if (!isPlainObject(m)) return false;
  const keys = Object.keys(m).sort();
  if (keys.length !== MILESTONE_KEYS.length || keys.some((key, i) => key !== MILESTONE_KEYS[i])) return false;
  return fullMatch(ID_PATTERN, m.id)
    && MILESTONE_KINDS.has(m.kind)
    && fullMatch(DEDUPE_KEY_PATTERN, m.dedupe_key)
    && isCalendarTime(m.occurred_at)
    && typeof m.celebrate === "boolean";
}

// seen is a Set of dedupe keys (anything with has); null or undefined means none seen.
export function shouldCelebrate(m, { reducedMotion = false, seen } = {}) {
  if (!isValidMilestone(m) || m.celebrate !== true || reducedMotion) return false;
  return !seen?.has(m.dedupe_key);
}

function readSeen(storage) {
  try {
    const parsed = JSON.parse(storage?.getItem(SEEN_STORAGE_KEY) ?? "[]");
    return Array.isArray(parsed) ? parsed.filter((key) => typeof key === "string") : [];
  } catch {
    // Storage blocked (private mode) or a stored value that is not JSON: read as no seen keys.
    return [];
  }
}

function writeSeen(storage, keys) {
  try {
    storage?.setItem(SEEN_STORAGE_KEY, JSON.stringify([...keys]));
  } catch {
    // Storage full or blocked: the key stays in memory for this page, the stated fallback.
  }
}

function createSeenStore(storage) {
  const memory = new Set();
  return {
    has: (key) => memory.has(key) || readSeen(storage).includes(key),
    add(key) {
      memory.add(key);
      writeSeen(storage, new Set([...readSeen(storage), ...memory]));
    },
  };
}

function checkGateOptions({ fire, now, win, minIntervalMs, maxPerSession, maxBurstMs }) {
  if (typeof fire !== "function") throw new TypeError("createConfettiGate: fire must be a function");
  if (typeof now !== "function") throw new TypeError("createConfettiGate: now must be a function");
  if (!hasMethods(win, ["addEventListener", "removeEventListener", "setTimeout", "clearTimeout"])) {
    throw new TypeError("createConfettiGate: win must be a window with event listeners and timers");
  }
  if (!(typeof maxBurstMs === "number" && maxBurstMs > 0 && maxBurstMs < AUTOPLAY_LIMIT_MS)) {
    throw new RangeError("createConfettiGate: maxBurstMs must be above 0 and below 5000 (WCAG 2.2.2)");
  }
  if (!(Number.isFinite(minIntervalMs) && minIntervalMs >= 0)) {
    throw new RangeError("createConfettiGate: minIntervalMs must be a number of 0 or more");
  }
  if (!(Number.isInteger(maxPerSession) && maxPerSession >= 1)) {
    throw new RangeError("createConfettiGate: maxPerSession must be a whole number of 1 or more");
  }
}

function reportFireError(win, error) {
  if (typeof win.reportError === "function") {
    win.reportError(error);
    return;
  }
  throw error;
}

// fire may return a stop function, a promise for one, or nothing to stop.
function adoptStop(result, onStop, onError) {
  if (typeof result === "function") {
    onStop(result);
  } else if (typeof result?.then === "function") {
    result.then((value) => {
      if (typeof value === "function") onStop(value);
    }, onError);
  }
}

// Ends on dismiss(), Escape or after maxBurstMs, whichever comes first; stop runs at most once.
function startBurst(result, win, maxBurstMs) {
  let stop = null;
  let ended = false;
  const onKeydown = (event) => {
    if (event?.key === "Escape") end();
  };
  const timer = win.setTimeout(() => end(), maxBurstMs);
  win.addEventListener("keydown", onKeydown, ESCAPE_LISTENER_OPTIONS);
  function end() {
    if (ended) return;
    ended = true;
    win.removeEventListener("keydown", onKeydown, ESCAPE_LISTENER_OPTIONS);
    win.clearTimeout(timer);
    if (stop) stop();
  }
  const onStop = (fn) => {
    if (ended) fn();
    else stop = fn;
  };
  adoptStop(result, onStop, (error) => {
    end();
    reportFireError(win, error);
  });
  return end;
}

export function createConfettiGate({
  fire, storage, now = defaultNow, win,
  minIntervalMs = DEFAULT_MIN_INTERVAL_MS,
  maxPerSession = DEFAULT_MAX_PER_SESSION,
  maxBurstMs = DEFAULT_MAX_BURST_MS,
} = {}) {
  checkGateOptions({ fire, now, win, minIntervalMs, maxPerSession, maxBurstMs });
  const seen = createSeenStore(storage);
  let firedCount = 0;
  let lastFiredAt = null;

  function refusal(m, at) {
    if (!isValidMilestone(m)) return "invalid";
    if (m.celebrate !== true) return "not-celebrate";
    if (prefersReducedMotion(win)) return "reduced-motion";
    if (seen.has(m.dedupe_key)) return "seen";
    if (lastFiredAt !== null && at - lastFiredAt < minIntervalMs) return "rate-limited";
    if (firedCount >= maxPerSession) return "session-cap";
    return null;
  }

  function tryCelebrate(m) {
    const at = now();
    const reason = refusal(m, at);
    if (reason) return { fired: false, reason };
    const result = fire({ disableForReducedMotion: true });
    seen.add(m.dedupe_key);
    firedCount += 1;
    lastFiredAt = at;
    return { fired: true, dismiss: startBurst(result, win, maxBurstMs) };
  }

  return { tryCelebrate };
}

function checkLottieOptions(player, { observe, maxLoops, onFallback }) {
  if (!hasMethods(player, ["play", "pause", "setFrame", "addEventListener", "removeEventListener"])) {
    throw new TypeError("lottieController: player must be a dotLottie player");
  }
  if (typeof observe !== "function") throw new TypeError("lottieController: observe must be a function");
  if (typeof onFallback !== "function") throw new TypeError("lottieController: onFallback must be a function");
  if (!(Number.isInteger(maxLoops) && maxLoops >= 1 && maxLoops <= MAX_LOOPS_LIMIT)) {
    throw new RangeError("lottieController: maxLoops must be a whole number from 1 to 3 (WCAG 2.2.2)");
  }
}

export function lottieController(player, {
  win, observe, maxLoops = DEFAULT_MAX_LOOPS, staticFrame = DEFAULT_STATIC_FRAME, onFallback,
} = {}) {
  checkLottieOptions(player, { observe, maxLoops, onFallback });
  const state = { loops: 0, visible: false, destroyed: false };
  const live = (fn) => (...args) => {
    if (!state.destroyed) fn(...args);
  };
  const motionAllowed = () => !prefersReducedMotion(win);
  const loopsLeft = () => state.loops < maxLoops;
  const freeze = () => {
    player.pause();
    player.setFrame(staticFrame);
  };
  const resume = () => {
    if (state.visible && loopsLeft() && motionAllowed()) player.play();
  };
  const handlers = {
    loop: live(() => {
      state.loops += 1;
      if (!loopsLeft()) freeze();
    }),
    // play() does nothing before load, so a player already on screen starts here.
    load: live(() => (motionAllowed() && loopsLeft() ? resume() : freeze())),
    loadError: live(() => onFallback()),
  };
  const onMotionChange = live(() => (motionAllowed() ? resume() : freeze()));
  const onVisible = live((visible) => {
    state.visible = visible === true;
    if (state.visible) resume();
    else player.pause();
  });

  if (!motionAllowed()) freeze();
  for (const [type, handler] of Object.entries(handlers)) player.addEventListener(type, handler);
  const query = typeof win?.matchMedia === "function" ? win.matchMedia(REDUCED_MOTION_QUERY) : null;
  query?.addEventListener?.("change", onMotionChange);
  const unobserve = observe(onVisible);

  function destroy() {
    if (state.destroyed) return;
    state.destroyed = true;
    for (const [type, handler] of Object.entries(handlers)) player.removeEventListener(type, handler);
    query?.removeEventListener?.("change", onMotionChange);
    if (typeof unobserve === "function") unobserve();
  }
  return { destroy };
}

const keyMatches = (key, expected) => (expected.length === 1 ? key.toLowerCase() === expected : key === expected);

function eventOrigin(event) {
  const path = typeof event.composedPath === "function" ? event.composedPath() : [];
  return path?.[0] ?? event.target;
}

function isEditable(node) {
  if (!node) return false;
  if (node.isContentEditable === true) return true;
  return typeof node.tagName === "string" && EDITABLE_TAGS.has(node.tagName.toUpperCase());
}

// Ignored keys neither advance nor reset the sequence.
function isIgnoredKeydown(event) {
  if (typeof event?.key !== "string" || MODIFIER_ONLY_KEYS.has(event.key)) return true;
  if (event.repeat || event.isComposing || event.ctrlKey || event.altKey || event.metaKey) return true;
  return isEditable(eventOrigin(event));
}

export function createKonamiListener({ optedIn, onUnlock, target } = {}) {
  if (optedIn !== true) return () => {};
  if (typeof onUnlock !== "function") throw new TypeError("createKonamiListener: onUnlock must be a function");
  if (!hasMethods(target, ["addEventListener", "removeEventListener"])) {
    throw new TypeError("createKonamiListener: target must be an event target such as window");
  }
  let step = 0;
  const onKeydown = (event) => {
    if (isIgnoredKeydown(event)) return;
    if (keyMatches(event.key, KONAMI_SEQUENCE[step])) {
      step += 1;
      if (step === KONAMI_SEQUENCE.length) {
        step = 0;
        onUnlock();
      }
      return;
    }
    step = keyMatches(event.key, KONAMI_SEQUENCE[0]) ? 1 : 0;
  };
  target.addEventListener("keydown", onKeydown);
  let listening = true;
  return () => {
    if (!listening) return;
    listening = false;
    target.removeEventListener("keydown", onKeydown);
  };
}
