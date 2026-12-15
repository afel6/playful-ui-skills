import { describe, test } from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import * as guards from "../../skills/playful-ui/references/guards.mjs";

const {
  prefersReducedMotion, isValidMilestone, shouldCelebrate, createConfettiGate,
  lottieController, createKonamiListener,
} = guards;

const HERE = path.dirname(fileURLToPath(import.meta.url));
const FIXTURES = path.join(HERE, "fixtures", "milestones");
const QUERY = "(prefers-reduced-motion: reduce)";
const SEEN_KEY = "playful-ui:seen-milestones";
const SEQ = ["ArrowUp", "ArrowUp", "ArrowDown", "ArrowDown", "ArrowLeft", "ArrowRight", "ArrowLeft", "ArrowRight", "b", "a"];

// ---------- helpers ----------
const ms = (over = {}) => ({
  id: "first-win", kind: "goal-reached", dedupe_key: "k1",
  occurred_at: "2026-01-02T03:04:05Z", celebrate: true, ...over,
});
const without = (key) => { const m = ms(); delete m[key]; return m; };
const km = (n) => ms({ dedupe_key: "k" + n });
const flush = async () => { for (let i = 0; i < 6; i++) await Promise.resolve(); };

function makeWin({ reduced = false } = {}) {
  const listeners = [];
  const timers = [];
  let nextId = 1;
  const mq = {
    matches: reduced, ls: [],
    addEventListener(t, h) { mq.ls.push({ t, h }); },
    removeEventListener(t, h) { mq.ls = mq.ls.filter((x) => x.h !== h); },
  };
  const win = {
    listeners, timers, mq, errors: [], queries: [], removed: [],
    addEventListener(type, handler, options) { listeners.push({ type, handler, options }); },
    removeEventListener(type, handler) {
      const i = listeners.findIndex((l) => l.type === type && l.handler === handler);
      if (i >= 0) listeners.splice(i, 1);
    },
    setTimeout(fn, ms2) { const id = nextId++; timers.push({ id, fn, ms: ms2 }); return id; },
    clearTimeout(id) { const i = timers.findIndex((t) => t.id === id); if (i >= 0) timers.splice(i, 1); },
    matchMedia(q) { win.queries.push(q); return mq; },
    reportError(e) { win.errors.push(e); },
    dispatch(type, event) { for (const l of [...listeners]) if (l.type === type) l.handler(event); },
    fireTimers() { for (const t of timers.splice(0)) t.fn(); },
    changeMQ(matches) { mq.matches = matches; for (const l of [...mq.ls]) l.h({ matches }); },
  };
  return win;
}

function makeClock() { const c = { t: 0 }; c.now = () => c.t; return c; }

function makeStorage(initial = {}) {
  const map = new Map(Object.entries(initial));
  return { map, sets: [], getItem: (k) => (map.has(k) ? map.get(k) : null),
    setItem(k, v) { this.sets.push([k, v]); map.set(k, v); } };
}
const throwingStorage = (which = ["getItem", "setItem"]) => {
  const s = makeStorage();
  for (const w of which) s[w] = () => { throw new Error("storage blocked"); };
  return s;
};

function makePlayer() {
  const p = { handlers: [], removed: [], calls: [] };
  p.play = () => p.calls.push("play");
  p.pause = () => p.calls.push("pause");
  p.setFrame = (n) => p.calls.push("setFrame:" + n);
  p.addEventListener = (type, handler) => p.handlers.push({ type, handler });
  p.removeEventListener = (type, handler) => {
    p.removed.push({ type, handler });
    p.handlers = p.handlers.filter((h) => !(h.type === type && h.handler === handler));
  };
  p.emit = (type, payload) => { for (const h of [...p.handlers]) if (h.type === type) h.handler(payload); };
  return p;
}

function lottie(over = {}) {
  const win = makeWin({ reduced: over.reduced });
  const player = makePlayer();
  const obs = { cb: null, unobserved: 0, calls: 0 };
  const observe = (cb) => { obs.cb = cb; obs.calls++; return () => { obs.unobserved++; }; };
  const fallbacks = [];
  const ctl = lottieController(player, { win, observe, onFallback: () => fallbacks.push(1), ...over.cfg });
  return { ctl, win, player, obs, fallbacks, calls: player.calls };
}
const FROZEN = ["pause", "setFrame:0"];

function keyEvent(key, over = {}) {
  const ev = { key, repeat: false, isComposing: false, ctrlKey: false, altKey: false, metaKey: false,
    target: { tagName: "BODY" }, pd: 0, sp: 0, ...over };
  ev.preventDefault = () => { ev.pd++; };
  ev.stopPropagation = () => { ev.sp++; };
  if (!("composedPath" in over)) ev.composedPath = () => [ev.target];
  return ev;
}

function konami(over = {}) {
  const target = makeWin();
  const k = { target, unlocks: 0, sent: [] };
  k.off = createKonamiListener({ optedIn: true, onUnlock: () => { k.unlocks++; }, target, ...over });
  k.send = (key, o) => { const e = keyEvent(key, o); k.sent.push(e); target.dispatch("keydown", e); return e; };
  k.play = (keys) => keys.forEach((key) => k.send(key));
  return k;
}

function gateSetup(o = {}) {
  const win = makeWin(o.win);
  const clock = makeClock();
  const opts = [];
  const st = { stops: 0 };
  const fire = o.fire ?? ((x) => { opts.push(x); return () => { st.stops++; }; });
  const gate = createConfettiGate({ fire, win, now: clock.now, storage: o.storage, ...o.cfg });
  return { gate, win, clock, opts, st, fire };
}
const keydownCount = (win) => win.listeners.filter((l) => l.type === "keydown").length;

// ---------- exports ----------
describe("exports", () => {
  test("exports exactly the nine public names", () => {
    assert.deepEqual(Object.keys(guards).sort(), [
      "DEFAULT_MAX_BURST_MS", "DEFAULT_MAX_PER_SESSION", "DEFAULT_MIN_INTERVAL_MS", "createConfettiGate",
      "createKonamiListener", "isValidMilestone", "lottieController", "prefersReducedMotion", "shouldCelebrate",
    ]);
  });
  test("DEFAULT_ constants have the stated values", () => {
    assert.equal(guards.DEFAULT_MIN_INTERVAL_MS, 30000);
    assert.equal(guards.DEFAULT_MAX_PER_SESSION, 3);
    assert.equal(guards.DEFAULT_MAX_BURST_MS, 3000);
  });
});

// ---------- prefersReducedMotion ----------
describe("prefersReducedMotion", () => {
  test("undefined win -> false", () => assert.equal(prefersReducedMotion(undefined), false));
  test("win without matchMedia function -> false", () => {
    assert.equal(prefersReducedMotion({}), false);
    assert.equal(prefersReducedMotion({ matchMedia: "x" }), false);
  });
  test("matches true -> true, asked with the exact query string", () => {
    const win = makeWin({ reduced: true });
    assert.equal(prefersReducedMotion(win), true);
    assert.deepEqual(win.queries, [QUERY]);
  });
  test("matches false -> false", () => assert.equal(prefersReducedMotion(makeWin()), false));
  test("only === true counts (truthy 1 -> false)", () => {
    assert.equal(prefersReducedMotion({ matchMedia: () => ({ matches: 1 }) }), false);
  });
});

// ---------- isValidMilestone ----------
describe("isValidMilestone", () => {
  test("a good milestone passes", () => assert.equal(isValidMilestone(ms()), true));
  test("key order is irrelevant", () => {
    const m = ms();
    assert.equal(isValidMilestone({ celebrate: m.celebrate, occurred_at: m.occurred_at, dedupe_key: m.dedupe_key, kind: m.kind, id: m.id }), true);
  });
  for (const v of [null, undefined, [], [ms()], "x", 5, true]) {
    test(`non-plain-object ${JSON.stringify(v)} -> false`, () => assert.equal(isValidMilestone(v), false));
  }
  test("extra key fails", () => assert.equal(isValidMilestone(ms({ user_email: "a@b.c" })), false));
  for (const key of ["id", "kind", "dedupe_key", "occurred_at", "celebrate"]) {
    test(`missing ${key} fails`, () => assert.equal(isValidMilestone(without(key)), false));
  }
  test("empty object fails", () => assert.equal(isValidMilestone({}), false));

  const goodIds = ["a", "9a", "a-", "x".repeat(64)];
  const badIds = ["x".repeat(65), "", "A", "-a", "a_b", "a b", "a@b", "é", "١", "a\n", "\na", "ok\n!!", "!!\nok", 5, null, ["a"], undefined];
  for (const id of goodIds) test(`id ok: ${id.slice(0, 12)} (len ${id.length})`, () => assert.equal(isValidMilestone(ms({ id })), true));
  // wrong impls: $ without full match / m flag / no typeof (String coercion of 5 or ["a"])
  for (const id of badIds) test(`id bad: ${JSON.stringify(id)}`, () => assert.equal(isValidMilestone(ms({ id })), false));

  for (const kind of ["first-run-complete", "setup-complete", "goal-reached", "streak", "custom"]) {
    test(`kind ok: ${kind}`, () => assert.equal(isValidMilestone(ms({ kind })), true));
  }
  for (const kind of ["Streak", "streak\n", "other", "", ["streak"], 5, null]) {
    test(`kind bad (exact case, no coercion): ${JSON.stringify(kind)}`, () => assert.equal(isValidMilestone(ms({ kind })), false));
  }

  const goodKeys = [":_-AZaz09", "a", "k".repeat(128)];
  const badKeys = ["", "k".repeat(129), "a b", "a@b.c", "a\n", "ok\n!!", "!!\nok", 5, null, ["a"], undefined];
  for (const dedupe_key of goodKeys) test(`dedupe_key ok (len ${dedupe_key.length})`, () => assert.equal(isValidMilestone(ms({ dedupe_key })), true));
  for (const dedupe_key of badKeys) test(`dedupe_key bad: ${JSON.stringify(dedupe_key)}`, () => assert.equal(isValidMilestone(ms({ dedupe_key })), false));

  // wrong impl: Date.parse-style leniency or lenient regex
  const goodDates = ["2026-01-02T03:04:05Z", "2026-01-02T03:04:05.1Z", "2026-01-02T03:04:05.123456Z",
    "2000-02-29T00:00:00Z", "2024-02-29T23:59:59.999999Z", "1600-02-29T00:00:00Z", "0001-01-01T00:00:00Z",
    "9999-12-31T23:59:59Z", "2100-02-28T00:00:00Z", "2026-04-30T00:00:00Z"];
  const badDates = ["2026-02-30T00:00:00Z", "2023-02-29T00:00:00Z", "1900-02-29T00:00:00Z", "2100-02-29T00:00:00Z",
    "2026-04-31T00:00:00Z", "2026-13-01T00:00:00Z", "2026-00-01T00:00:00Z", "2026-01-00T00:00:00Z",
    "2026-01-02T24:00:00Z", "2026-01-02T03:60:00Z", "2026-01-02T03:04:60Z", "0000-01-01T00:00:00Z",
    "+002026-01-02T03:04:05Z", "2026-01-02T03:04:05.1234567Z", "2026-01-02T03:04:05.Z",
    "2026-01-02T03:04:05z", "2026-01-02t03:04:05Z", "2026-01-02 03:04:05Z", "2026-01-02T03:04:05",
    "2026-01-02T03:04Z", "2026-01-02", "2026-01-02T03:04:05+00:00", "", "2026-01-02T03:04:05Z\n",
    "\n2026-01-02T03:04:05Z", "x2026-01-02T03:04:05Z", "2026-01-02T03:04:05Zx",
    "2026-01-02T03:04:05Z\n2026-01-02T03:04:05Z", "٢٠٢٦-01-02T03:04:05Z",
    "２０２６-01-02T03:04:05Z", 1767323045, null, ["2026-01-02T03:04:05Z"], undefined];
  for (const occurred_at of goodDates) test(`occurred_at ok: ${occurred_at}`, () => assert.equal(isValidMilestone(ms({ occurred_at })), true));
  for (const occurred_at of badDates) test(`occurred_at bad: ${JSON.stringify(occurred_at)}`, () => assert.equal(isValidMilestone(ms({ occurred_at })), false));

  for (const celebrate of [true, false]) test(`celebrate ok: ${celebrate}`, () => assert.equal(isValidMilestone(ms({ celebrate })), true));
  // wrong impl: truthiness check instead of typeof boolean
  for (const celebrate of [1, 0, "true", "false", null, undefined, [], {}]) {
    test(`celebrate bad: ${JSON.stringify(celebrate)}`, () => assert.equal(isValidMilestone(ms({ celebrate })), false));
  }
});

// ---------- shouldCelebrate ----------
describe("shouldCelebrate", () => {
  test("good milestone -> true, also with no second argument", () => {
    assert.equal(shouldCelebrate(ms()), true);
    assert.equal(shouldCelebrate(ms(), { reducedMotion: false, seen: new Set() }), true);
  });
  test("malformed -> false", () => assert.equal(shouldCelebrate(ms({ id: "A" })), false));
  test("celebrate false -> false", () => assert.equal(shouldCelebrate(ms({ celebrate: false })), false));
  test("seen Set holding dedupe_key -> false; a different key stays true", () => {
    assert.equal(shouldCelebrate(ms(), { seen: new Set(["k1"]) }), false);
    assert.equal(shouldCelebrate(ms(), { seen: new Set(["other"]) }), true);
  });
  test("seen null -> true (none seen)", () => assert.equal(shouldCelebrate(ms(), { seen: null }), true));
  test("reducedMotion true -> false", () => assert.equal(shouldCelebrate(ms(), { reducedMotion: true }), false));
});

// ---------- createConfettiGate ----------
describe("createConfettiGate construction", () => {
  const base = () => ({ fire: () => {}, win: makeWin() });
  test("missing or non-function fire -> TypeError", () => {
    assert.throws(() => createConfettiGate({ win: makeWin() }), TypeError);
    assert.throws(() => createConfettiGate({ fire: "x", win: makeWin() }), TypeError);
  });
  test("missing win -> TypeError", () => assert.throws(() => createConfettiGate({ fire: () => {} }), TypeError));
  for (const m of ["addEventListener", "removeEventListener", "setTimeout", "clearTimeout"]) {
    test(`win without ${m} -> TypeError`, () => {
      const win = makeWin(); delete win[m];
      assert.throws(() => createConfettiGate({ fire: () => {}, win }), TypeError);
    });
  }
  test("now must be a function when given; omitted is fine", () => {
    assert.throws(() => createConfettiGate({ ...base(), now: 5 }), TypeError);
    assert.doesNotThrow(() => createConfettiGate(base()));
  });
  // wrong impl: <= 5000 accepted, or 0 / NaN let through
  for (const maxBurstMs of [5000, 6000, 0, -1, NaN, "3000"]) {
    test(`maxBurstMs ${JSON.stringify(maxBurstMs)} -> RangeError`, () => assert.throws(() => createConfettiGate({ ...base(), maxBurstMs }), RangeError));
  }
  test("maxBurstMs 4999 accepted", () => assert.doesNotThrow(() => createConfettiGate({ ...base(), maxBurstMs: 4999 })));
  for (const minIntervalMs of [-1, NaN, Infinity]) {
    test(`minIntervalMs ${minIntervalMs} -> RangeError`, () => assert.throws(() => createConfettiGate({ ...base(), minIntervalMs }), RangeError));
  }
  test("minIntervalMs 0 accepted", () => assert.doesNotThrow(() => createConfettiGate({ ...base(), minIntervalMs: 0 })));
  for (const maxPerSession of [0, 1.5, NaN, -2]) {
    test(`maxPerSession ${maxPerSession} -> RangeError`, () => assert.throws(() => createConfettiGate({ ...base(), maxPerSession }), RangeError));
  }
});

describe("createConfettiGate firing and burst end", () => {
  test("fires once, synchronously, with disableForReducedMotion true; returns {fired:true, dismiss}", () => {
    const { gate, opts } = gateSetup();
    const r = gate.tryCelebrate(km(1));
    assert.equal(r.fired, true);
    assert.equal(typeof r.dismiss, "function");
    assert.equal(opts.length, 1);
    assert.equal(opts[0].disableForReducedMotion, true);
  });
  test("adds one capture keydown listener and a timer of 3000 ms by default", () => {
    const { gate, win } = gateSetup();
    gate.tryCelebrate(km(1));
    assert.equal(keydownCount(win), 1);
    assert.equal(win.listeners[0].options.capture, true);
    assert.deepEqual(win.timers.map((t) => t.ms), [3000]);
  });
  test("custom maxBurstMs sets the timer delay", () => {
    const { gate, win } = gateSetup({ cfg: { maxBurstMs: 4999 } });
    gate.tryCelebrate(km(1));
    assert.equal(win.timers[0].ms, 4999);
  });
  test("the timer callback ends the burst: listener removed, stop called once", () => {
    const { gate, win, st } = gateSetup();
    gate.tryCelebrate(km(1));
    win.fireTimers();
    assert.equal(keydownCount(win), 0);
    assert.equal(st.stops, 1);
  });
  test("Escape ends the burst, calls stop, clears timer, removes listener; no preventDefault/stopPropagation", () => {
    const { gate, win, st } = gateSetup();
    gate.tryCelebrate(km(1));
    const ev = keyEvent("Escape");
    win.dispatch("keydown", ev);
    assert.equal(st.stops, 1);
    assert.equal(keydownCount(win), 0);
    assert.equal(win.timers.length, 0);
    assert.equal(ev.pd, 0);
    assert.equal(ev.sp, 0);
  });
  test("other keys do nothing (burst still on, listener kept)", () => {
    const { gate, win, st } = gateSetup();
    gate.tryCelebrate(km(1));
    win.dispatch("keydown", keyEvent("a"));
    assert.equal(st.stops, 0);
    assert.equal(keydownCount(win), 1);
  });
  test("Escape after auto-end and dismiss twice never call stop a second time", () => {
    const { gate, win, st } = gateSetup();
    const r = gate.tryCelebrate(km(1));
    win.fireTimers();
    win.dispatch("keydown", keyEvent("Escape"));
    r.dismiss();
    r.dismiss();
    assert.equal(st.stops, 1);
  });
  test("dismiss() removes listener and timer and calls stop once", () => {
    const { gate, win, st } = gateSetup();
    gate.tryCelebrate(km(1)).dismiss();
    assert.equal(keydownCount(win), 0);
    assert.equal(win.timers.length, 0);
    assert.equal(st.stops, 1);
  });
  test("fire returning nothing or a non-function: ending is safe", () => {
    for (const ret of [undefined, 5, {}]) {
      const { gate, win } = gateSetup({ fire: () => ret });
      const r = gate.tryCelebrate(km(1));
      assert.doesNotThrow(() => r.dismiss());
      assert.equal(keydownCount(win), 0);
    }
  });
  test("stop from a promise: dismiss before it resolves -> stop called when it arrives, once", async () => {
    let resolve; let stops = 0;
    const p = new Promise((r) => { resolve = r; });
    const { gate } = gateSetup({ fire: () => p });
    const r = gate.tryCelebrate(km(1));
    r.dismiss();
    assert.equal(stops, 0);
    resolve(() => { stops++; });
    await flush();
    assert.equal(stops, 1);
  });
  test("stop from a promise already resolved: dismiss calls it once", async () => {
    let stops = 0;
    const { gate } = gateSetup({ fire: () => Promise.resolve(() => { stops++; }) });
    const r = gate.tryCelebrate(km(1));
    await flush();
    r.dismiss();
    r.dismiss();
    assert.equal(stops, 1);
  });
  test("rejecting fire promise: listener and timer removed, win.reportError gets the same error", async () => {
    const err = new Error("boom");
    const { gate, win } = gateSetup({ fire: () => Promise.reject(err) });
    gate.tryCelebrate(km(1));
    await flush();
    assert.equal(keydownCount(win), 0);
    assert.equal(win.timers.length, 0);
    assert.equal(win.errors.length, 1);
    assert.equal(win.errors[0], err);
  });
  test("synchronous throw propagates; nothing recorded, no listener, no timer; same key fires later", () => {
    const err = new Error("sync boom");
    let n = 0; const ok = [];
    const fire = () => { if (n++ === 0) throw err; ok.push(1); };
    const { gate, win } = gateSetup({ fire });
    assert.throws(() => gate.tryCelebrate(km(1)), (e) => e === err);
    assert.equal(keydownCount(win), 0);
    assert.equal(win.timers.length, 0);
    assert.equal(gate.tryCelebrate(km(1)).fired, true);
    assert.equal(ok.length, 1);
  });
});

describe("createConfettiGate refusals", () => {
  const attempt = (gate, m) => gate.tryCelebrate(m);
  test("invalid beats everything, even under reduced motion", () => {
    const { gate } = gateSetup({ win: { reduced: true } });
    assert.deepEqual(attempt(gate, ms({ id: "A", celebrate: false })), { fired: false, reason: "invalid" });
  });
  test("not-celebrate beats reduced-motion", () => {
    const { gate } = gateSetup({ win: { reduced: true } });
    assert.deepEqual(attempt(gate, ms({ celebrate: false })), { fired: false, reason: "not-celebrate" });
  });
  test("a seen key under reduced motion gives reduced-motion (reduced beats seen)", () => {
    const { gate, win } = gateSetup();
    gate.tryCelebrate(km(1)).dismiss();
    win.mq.matches = true;
    assert.equal(attempt(gate, km(1)).reason, "reduced-motion");
  });
  test("reduced motion is read at call time, not at creation", () => {
    const { gate, win, opts } = gateSetup();
    win.mq.matches = true;
    assert.equal(attempt(gate, km(1)).reason, "reduced-motion");
    assert.equal(opts.length, 0);
  });
  test("seen beats rate-limited (same key right after a fire)", () => {
    const { gate } = gateSetup();
    gate.tryCelebrate(km(1));
    assert.equal(attempt(gate, km(1)).reason, "seen");
  });
  test("rate-limited beats session-cap", () => {
    const { gate } = gateSetup({ cfg: { maxPerSession: 1 } });
    gate.tryCelebrate(km(1));
    assert.equal(attempt(gate, km(2)).reason, "rate-limited");
  });
  // wrong impl: lastFire initialised to 0 -> first call at now() === 0 rate-limited
  test("the first celebration at now() = 0 is not rate-limited", () => {
    const { gate, clock } = gateSetup();
    assert.equal(clock.now(), 0);
    assert.equal(attempt(gate, km(1)).fired, true);
  });
  test("rate-limited at 29999 ms, allowed at 30000 ms", () => {
    const { gate, clock } = gateSetup();
    gate.tryCelebrate(km(1)).dismiss();
    clock.t = 29999;
    assert.deepEqual(attempt(gate, km(2)), { fired: false, reason: "rate-limited" });
    clock.t = 30000;
    assert.equal(attempt(gate, km(2)).fired, true);
  });
  test("custom minIntervalMs is honoured", () => {
    const { gate, clock } = gateSetup({ cfg: { minIntervalMs: 100 } });
    gate.tryCelebrate(km(1));
    clock.t = 99;
    assert.equal(attempt(gate, km(2)).reason, "rate-limited");
    clock.t = 100;
    assert.equal(attempt(gate, km(2)).fired, true);
  });
  test("session-cap after 3 fires (distinct keys, clock advanced)", () => {
    const { gate, clock } = gateSetup();
    for (let i = 1; i <= 3; i++) { clock.t = i * 30000; assert.equal(gate.tryCelebrate(km(i)).fired, true); }
    clock.t = 4 * 30000;
    assert.deepEqual(attempt(gate, km(4)), { fired: false, reason: "session-cap" });
  });
  test("session-cap with minIntervalMs 0 and maxPerSession 2", () => {
    const { gate } = gateSetup({ cfg: { minIntervalMs: 0, maxPerSession: 2 } });
    gate.tryCelebrate(km(1)); gate.tryCelebrate(km(2));
    assert.equal(attempt(gate, km(3)).reason, "session-cap");
  });
  test("refused calls record nothing: reduced-motion refusal, then motion allowed -> fires", () => {
    const { gate, win } = gateSetup({ win: { reduced: true } });
    assert.equal(attempt(gate, km(1)).reason, "reduced-motion");
    win.mq.matches = false;
    assert.equal(attempt(gate, km(1)).fired, true);
  });
  test("a session-capped refusal never calls fire", () => {
    const { gate, clock, opts } = gateSetup({ cfg: { maxPerSession: 1 } });
    gate.tryCelebrate(km(1));
    clock.t = 30000;
    gate.tryCelebrate(km(2));
    assert.equal(opts.length, 1);
  });
});

describe("createConfettiGate storage", () => {
  test("seen keys are stored as a JSON array under the shared key", () => {
    const storage = makeStorage();
    const { gate } = gateSetup({ storage });
    gate.tryCelebrate(km(1));
    assert.deepEqual(JSON.parse(storage.getItem(SEEN_KEY)), ["k1"]);
  });
  test("a later key is stored too", () => {
    const storage = makeStorage();
    const { gate, clock } = gateSetup({ storage });
    gate.tryCelebrate(km(1)); clock.t = 30000; gate.tryCelebrate(km(2));
    assert.deepEqual(JSON.parse(storage.getItem(SEEN_KEY)).sort(), ["k1", "k2"]);
  });
  test("a new gate on the same storage refuses a key the previous gate fired", () => {
    const storage = makeStorage();
    gateSetup({ storage }).gate.tryCelebrate(km(1));
    assert.deepEqual(gateSetup({ storage }).gate.tryCelebrate(km(1)), { fired: false, reason: "seen" });
  });
  test("keys stored by someone else are seen", () => {
    const storage = makeStorage({ [SEEN_KEY]: '["k9"]' });
    assert.equal(gateSetup({ storage }).gate.tryCelebrate(km(9)).reason, "seen");
  });
  for (const raw of ["not json", "{}", "5", '"k1"', "null"]) {
    test(`stored value ${raw} reads as no seen keys`, () => {
      const storage = makeStorage({ [SEEN_KEY]: raw });
      assert.equal(gateSetup({ storage }).gate.tryCelebrate(km(1)).fired, true);
    });
  }
  test("non-string entries are ignored, string entries kept", () => {
    const storage = makeStorage({ [SEEN_KEY]: '[5,null,"k2"]' });
    const { gate } = gateSetup({ storage });
    assert.equal(gate.tryCelebrate(km(2)).reason, "seen");
    assert.equal(gate.tryCelebrate(km(1)).fired, true);
  });
  test("storage throwing on get and set: still fires, no throw, repeat refused in memory", () => {
    const { gate } = gateSetup({ storage: throwingStorage() });
    assert.equal(gate.tryCelebrate(km(1)).fired, true);
    assert.equal(gate.tryCelebrate(km(1)).reason, "seen");
  });
  test("only setItem throwing: still fires and repeat refused", () => {
    const { gate } = gateSetup({ storage: throwingStorage(["setItem"]) });
    assert.equal(gate.tryCelebrate(km(1)).fired, true);
    assert.equal(gate.tryCelebrate(km(1)).reason, "seen");
  });
  test("only getItem throwing: still fires", () => {
    const { gate } = gateSetup({ storage: throwingStorage(["getItem"]) });
    assert.equal(gate.tryCelebrate(km(1)).fired, true);
  });
});

// ---------- lottieController ----------
describe("lottieController", () => {
  const ok = () => ({ win: makeWin(), observe: () => {}, onFallback: () => {} });
  for (const m of ["play", "pause", "setFrame", "addEventListener", "removeEventListener"]) {
    test(`player without ${m} -> TypeError`, () => {
      const p = makePlayer(); delete p[m];
      assert.throws(() => lottieController(p, ok()), TypeError);
    });
  }
  test("observe and onFallback must be functions -> TypeError", () => {
    assert.throws(() => lottieController(makePlayer(), { ...ok(), observe: undefined }), TypeError);
    assert.throws(() => lottieController(makePlayer(), { ...ok(), onFallback: "x" }), TypeError);
  });
  for (const maxLoops of [4, 0, 1.5, NaN, -1]) {
    test(`maxLoops ${maxLoops} -> RangeError`, () => assert.throws(() => lottieController(makePlayer(), { ...ok(), maxLoops }), RangeError));
  }
  for (const maxLoops of [1, 2, 3]) test(`maxLoops ${maxLoops} accepted`, () => assert.doesNotThrow(() => lottieController(makePlayer(), { ...ok(), maxLoops })));

  test("listens to exactly loop, load, loadError", () => {
    const { player } = lottie();
    assert.deepEqual(player.handlers.map((h) => h.type).sort(), ["load", "loadError", "loop"]);
  });
  test("observe is called once at creation", () => assert.equal(lottie().obs.calls, 1));
  // wrong impl: counts 'complete' instead of 'loop'
  test("5 'complete' events never freeze", () => {
    const { player, calls } = lottie();
    for (let i = 0; i < 5; i++) player.emit("complete");
    assert.deepEqual(calls, []);
  });
  test("freezes exactly on the 3rd loop (pause then setFrame(0)), not the 2nd", () => {
    const { player, calls } = lottie();
    player.emit("loop"); player.emit("loop");
    assert.deepEqual(calls, []);
    player.emit("loop");
    assert.deepEqual(calls, FROZEN);
  });
  test("one 'loop' event is one loop whatever its payload", () => {
    const { player, calls } = lottie();
    player.emit("loop", { loopCount: 99 }); player.emit("loop", { loopCount: 99 });
    assert.deepEqual(calls, []);
  });
  test("custom staticFrame and maxLoops are honoured", () => {
    const { player, calls } = lottie({ cfg: { maxLoops: 2, staticFrame: 7 } });
    player.emit("loop");
    assert.deepEqual(calls, []);
    player.emit("loop");
    assert.deepEqual(calls, ["pause", "setFrame:7"]);
  });
  test("off-screen pauses without freezing", () => { const { obs, calls } = lottie(); obs.cb(false); assert.deepEqual(calls, ["pause"]); });
  test("back on-screen resumes while loops remain", () => {
    const { obs, calls } = lottie();
    obs.cb(false); calls.length = 0;
    obs.cb(true);
    assert.deepEqual(calls, ["play"]);
  });
  test("back on-screen does not play once loops are used up", () => {
    const { obs, player, calls } = lottie();
    for (let i = 0; i < 3; i++) player.emit("loop");
    calls.length = 0;
    obs.cb(true);
    assert.deepEqual(calls, []);
  });
  test("on-screen does not play under reduced motion", () => {
    const { obs, win, calls } = lottie();
    obs.cb(false); win.mq.matches = true; calls.length = 0;
    obs.cb(true);
    assert.deepEqual(calls, []);
  });
  test("reduced motion at creation freezes; visibility true does not play", () => {
    const { obs, calls } = lottie({ reduced: true });
    assert.deepEqual(calls, FROZEN);
    obs.cb(true);
    assert.deepEqual(calls, FROZEN);
  });
  test("'load' re-freezes under reduced motion", () => {
    const { obs, player, calls } = lottie({ reduced: true });
    obs.cb(true); calls.length = 0;
    player.emit("load");
    assert.deepEqual(calls, FROZEN);
  });
  test("'load' plays when the player is visible, motion is allowed and loops remain", () => {
    const { obs, player, calls } = lottie();
    obs.cb(true); calls.length = 0;
    player.emit("load");
    assert.deepEqual(calls, ["play"]);
  });
  test("'load' does not play when the player was never visible or last left the screen", () => {
    const a = lottie(); a.player.emit("load");
    const b = lottie(); b.obs.cb(true); b.obs.cb(false); b.calls.length = 0; b.player.emit("load");
    assert.deepEqual([a.calls, b.calls], [[], []]);
  });
  test("'load' after the loops are used up freezes and does not play", () => {
    const { obs, player, calls } = lottie();
    obs.cb(true);
    for (let i = 0; i < 3; i++) player.emit("loop");
    calls.length = 0;
    player.emit("load");
    assert.deepEqual(calls, FROZEN);
  });
  test("media query change to reduce freezes", () => {
    const { win, obs, calls } = lottie();
    obs.cb(true); calls.length = 0;
    win.changeMQ(true);
    assert.deepEqual(calls, FROZEN);
  });
  test("media query back to no-preference plays when visible", () => {
    const { win, obs, calls } = lottie();
    obs.cb(true); win.changeMQ(true); calls.length = 0;
    win.changeMQ(false);
    assert.deepEqual(calls, ["play"]);
  });
  test("media query back to no-preference does not play when off-screen or out of loops", () => {
    const a = lottie();
    a.obs.cb(false); a.win.changeMQ(true); a.calls.length = 0; a.win.changeMQ(false);
    assert.deepEqual(a.calls, []);
    const b = lottie();
    b.obs.cb(true);
    for (let i = 0; i < 3; i++) b.player.emit("loop");
    b.calls.length = 0; b.win.changeMQ(false);
    assert.deepEqual(b.calls, []);
  });
  test("matchMedia result without addEventListener does not throw", () => {
    const win = { matchMedia: () => ({ matches: false }) };
    assert.doesNotThrow(() => lottieController(makePlayer(), { win, observe: () => {}, onFallback: () => {} }));
  });
  test("'loadError' calls onFallback once per event", () => {
    const { player, fallbacks } = lottie();
    player.emit("loadError");
    assert.equal(fallbacks.length, 1);
    player.emit("loadError");
    assert.equal(fallbacks.length, 2);
  });
  test("destroy removes the same handler functions, the media listener, and unobserves", () => {
    const { ctl, player, win, obs } = lottie();
    const added = [...player.handlers];
    ctl.destroy();
    assert.equal(player.removed.length, 3);
    for (const a of added) assert.ok(player.removed.some((r) => r.type === a.type && r.handler === a.handler));
    assert.equal(win.mq.ls.length, 0);
    assert.equal(obs.unobserved, 1);
  });
  test("events after destroy do nothing, even through the old handlers; destroy twice is harmless", () => {
    const { ctl, player, win, obs, calls, fallbacks } = lottie();
    const added = [...player.handlers];
    const mqHandler = win.mq.ls[0].h;
    ctl.destroy();
    for (let i = 0; i < 3; i++) added.find((h) => h.type === "loop").handler({});
    added.find((h) => h.type === "loadError").handler({});
    added.find((h) => h.type === "load").handler({});
    mqHandler({ matches: true });
    assert.deepEqual(calls, []);
    assert.equal(fallbacks.length, 0);
    assert.doesNotThrow(() => ctl.destroy());
    assert.equal(obs.unobserved >= 1, true);
  });
  test("observe returning a non-function: destroy does not throw", () => {
    const ctl = lottieController(makePlayer(), { win: makeWin(), observe: () => 5, onFallback: () => {} });
    assert.doesNotThrow(() => ctl.destroy());
  });
});

// ---------- createKonamiListener ----------
describe("createKonamiListener", () => {
  for (const optedIn of [false, "true", 1, undefined, null]) {
    test(`optedIn ${JSON.stringify(optedIn)} adds no listener and returns a no-op function`, () => {
      const target = makeWin();
      const off = createKonamiListener({ optedIn, onUnlock: () => {}, target });
      assert.equal(target.listeners.length, 0);
      assert.equal(typeof off, "function");
      assert.doesNotThrow(() => off());
    });
  }
  test("optedIn true needs a function onUnlock and a target with add/removeEventListener -> TypeError", () => {
    assert.throws(() => createKonamiListener({ optedIn: true, target: makeWin() }), TypeError);
    assert.throws(() => createKonamiListener({ optedIn: true, onUnlock: () => {} }), TypeError);
    assert.throws(() => createKonamiListener({ optedIn: true, onUnlock: () => {}, target: { addEventListener() {} } }), TypeError);
  });
  test("adds exactly one keydown listener", () => {
    const k = konami();
    assert.deepEqual(k.target.listeners.map((l) => l.type), ["keydown"]);
  });
  test("not unlocked one key short", () => { const k = konami(); k.play(SEQ.slice(0, 9)); assert.equal(k.unlocks, 0); });
  // wrong impl: case-sensitive letters
  test("letters match case-insensitively (B, A)", () => { const k = konami(); k.play([...SEQ.slice(0, 8), "B", "A"]); assert.equal(k.unlocks, 1); });
  test("arrow names are exact (arrowup does not match)", () => {
    const k = konami();
    k.play(["arrowup", ...SEQ.slice(1)]);
    assert.equal(k.unlocks, 0);
  });
  test("fires again on a second full sequence, once per completion", () => {
    const k = konami();
    k.play(SEQ); assert.equal(k.unlocks, 1);
    k.play(SEQ); assert.equal(k.unlocks, 2);
  });
  // wrong impl: any wrong key resets to 0 (loses the ArrowUp restart)
  test("a wrong ArrowUp restarts at step 1: Up Up Down Up then the rest after one Up unlocks", () => {
    const k = konami();
    k.play(["ArrowUp", "ArrowUp", "ArrowDown", "ArrowUp", ...SEQ.slice(1)]);
    assert.equal(k.unlocks, 1);
  });
  // wrong impl: wrong ArrowUp keeps its progress
  test("Up Up Up Down Down Left Right Left Right b a does NOT unlock", () => {
    const k = konami();
    k.play(["ArrowUp", "ArrowUp", "ArrowUp", "ArrowDown", "ArrowDown", "ArrowLeft", "ArrowRight", "ArrowLeft", "ArrowRight", "b", "a"]);
    assert.equal(k.unlocks, 0);
  });
  test("another wrong key resets to 0 (extra b before a)", () => {
    const k = konami();
    k.play([...SEQ.slice(0, 9), "b", "a"]);
    assert.equal(k.unlocks, 0);
  });
  test("a wrong key from a plain target resets progress (control for the ignore cases)", () => {
    const k = konami();
    k.play(SEQ.slice(0, 3)); k.send("x"); k.play(SEQ.slice(3));
    assert.equal(k.unlocks, 0);
  });
  test("never calls preventDefault or stopPropagation", () => {
    const k = konami();
    k.play(SEQ); k.send("x"); k.send("Escape");
    for (const e of k.sent) { assert.equal(e.pd, 0); assert.equal(e.sp, 0); }
  });

  const input = { tagName: "INPUT" };
  const shadowHost = { tagName: "DIV" };
  const ignored = [
    ["repeat", ["x", "ArrowDown"], { repeat: true }],
    ["isComposing", ["x", "ArrowDown"], { isComposing: true }],
    ["ctrlKey", ["x", "ArrowDown"], { ctrlKey: true }],
    ["altKey", ["x", "ArrowDown"], { altKey: true }],
    ["metaKey", ["x", "ArrowDown"], { metaKey: true }],
    ["Shift key", ["Shift"], {}],
    ["CapsLock key", ["CapsLock"], {}],
    ["missing key", [undefined], {}],
    ["INPUT target", ["x", "ArrowDown"], { target: input }],
    ["lowercase input target", ["x", "ArrowDown"], { target: { tagName: "input" } }],
    ["TEXTAREA target", ["x", "ArrowDown"], { target: { tagName: "TEXTAREA" } }],
    ["select target", ["x", "ArrowDown"], { target: { tagName: "select" } }],
    ["contenteditable host", ["x", "ArrowDown"], { target: { tagName: "DIV", isContentEditable: true } }],
    ["child inside a contenteditable host", ["x", "ArrowDown"], { target: { tagName: "SPAN", isContentEditable: true } }],
    ["shadow-DOM input (composedPath()[0]) under a host target", ["x", "ArrowDown"], { target: shadowHost, composedPath: () => [input, shadowHost] }],
    ["composedPath() returning [] falls back to an input target", ["x", "ArrowDown"], { target: input, composedPath: () => [] }],
    ["composedPath missing falls back to an input target", ["x", "ArrowDown"], { target: input, composedPath: undefined }],
  ];
  // an ignored event neither advances nor resets: counting it as a wrong key breaks the later unlock
  for (const [name, keys, over] of ignored) {
    for (const key of keys) {
      test(`ignored mid-sequence (${name}, key ${String(key)})`, () => {
        const k = konami();
        k.play(SEQ.slice(0, 3));
        k.send(key, over);
        k.play(SEQ.slice(3));
        assert.equal(k.unlocks, 1);
      });
    }
  }
  test("origin is composedPath()[0] when present, not the target (plain path under an input target counts)", () => {
    const k = konami();
    k.play(SEQ.slice(0, 3));
    k.send("x", { target: input, composedPath: () => [{ tagName: "DIV" }] });
    k.play(SEQ.slice(3));
    assert.equal(k.unlocks, 0);
  });
  test("unsubscribe removes the listener; calling it twice is harmless", () => {
    const k = konami();
    k.off();
    assert.equal(k.target.listeners.length, 0);
    assert.doesNotThrow(() => k.off());
    k.play(SEQ);
    assert.equal(k.unlocks, 0);
  });
});

// ---------- shared fixture agreement ----------
function hasDuplicateKey(text) {
  const stack = []; // a Set per open object, null per open array
  let i = 0;
  while (i < text.length) {
    const c = text[i];
    if (c === '"') {
      let j = i + 1;
      while (text[j] !== '"') j += text[j] === "\\" ? 2 : 1;
      const raw = text.slice(i, j + 1);
      i = j + 1;
      const top = stack[stack.length - 1];
      let k = i;
      while (/\s/.test(text[k])) k++;
      if (top instanceof Set && text[k] === ":") {
        const key = JSON.parse(raw);
        if (top.has(key)) return true;
        top.add(key);
      }
      continue;
    }
    if (c === "{") stack.push(new Set());
    else if (c === "[") stack.push(null);
    else if (c === "}" || c === "]") stack.pop();
    i++;
  }
  return false;
}
const isObj = (v) => v !== null && typeof v === "object" && !Array.isArray(v);

function judge(v) {
  if (!isObj(v)) return false;
  if (!Object.hasOwn(v, "data") && !Object.hasOwn(v, "meta")) return isValidMilestone(v);
  if (!Object.hasOwn(v, "meta")) return true;
  if (!isObj(v.meta)) return false;
  if (!Object.hasOwn(v.meta, "milestone_unlocked") || v.meta.milestone_unlocked === null) return true;
  return isValidMilestone(v.meta.milestone_unlocked);
}

function verdict(raw) {
  const text = raw.startsWith("\uFEFF") ? raw.slice(1) : raw;
  let value;
  try { value = JSON.parse(text); } catch { return false; }
  return !hasDuplicateKey(text) && judge(value);
}

function jsonFiles(folder) {
  const dir = path.join(FIXTURES, folder);
  if (!fs.existsSync(dir)) return [];
  return fs.readdirSync(dir).filter((f) => f.endsWith(".json")).sort();
}

describe("shared milestone fixtures", () => {
  test("both fixture folders exist and hold .json files", () => {
    assert.ok(jsonFiles("valid").length > 0, "valid/ is missing or empty");
    assert.ok(jsonFiles("invalid").length > 0, "invalid/ is missing or empty");
  });
  for (const folder of ["valid", "invalid"]) {
    for (const file of jsonFiles(folder)) {
      test(`${folder}/${file} is judged ${folder}`, () => {
        const raw = fs.readFileSync(path.join(FIXTURES, folder, file), "utf8");
        assert.equal(verdict(raw), folder === "valid");
      });
    }
  }
});
