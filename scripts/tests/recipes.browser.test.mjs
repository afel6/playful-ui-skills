// Runs the skill recipes against the pinned libraries in package.json, in a headless system browser.
// Each recipe is cut from its reference file by a signature string, so a recipe that drifts from the
// library API, or disappears, fails here. DOM and computed-style assertions only: no screenshots.
// Browser: PW_CHANNEL (default msedge on Windows, chrome elsewhere). No network beyond 127.0.0.1.
import { after, before, describe, test } from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import http from "node:http";
import path from "node:path";
import { fileURLToPath } from "node:url";
import * as esbuild from "esbuild";
import { chromium } from "playwright-core";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..");
const GUARDS_MD = "skills/playful-ui/references/guards.md";
const RECIPES_MD = "skills/website-easter-eggs/references/recipes.md";
const SNIPPETS_MD = "skills/professional-microinteractions/references/snippets.md";
const GUARDS_MJS = path.join(ROOT, "skills", "playful-ui", "references", "guards.mjs");
const WASM = path.join(ROOT, "node_modules", "@lottiefiles", "dotlottie-web", "dist", "dotlottie-player.wasm");
const SITE_CONFIG = "export const siteConfig = { easterEggs: true };"; // the site's own config, test fixture
const RESOURCE_404 = /Failed to load resource/;
const LOTTIE_404 = /^Failed to load animation data from URL: \/missing\.json\./; // dotLottie logs it itself

export function fences(rel) {
  const lines = fs.readFileSync(path.join(ROOT, rel), "utf8").split(/\r?\n/);
  const out = [];
  let open = null;
  for (const line of lines) {
    const mark = /^```(\w*)\s*$/.exec(line);
    if (mark && open === null) open = { lang: mark[1], body: [] };
    else if (mark) {
      out.push({ lang: open.lang, body: open.body.join("\n") });
      open = null;
    } else if (open) open.body.push(line);
  }
  return out;
}

export function recipe(rel, signature, lang) {
  const hits = fences(rel).filter((f) => (!lang || f.lang === lang) && f.body.includes(signature));
  if (hits.length !== 1) throw new Error(`recipe not found once in ${rel}: ${signature} (${hits.length} matches)`);
  return hits[0].body;
}

const files = new Map();
let server;
let base;
let browser;

before(async () => {
  server = http.createServer((req, res) => {
    const file = files.get(new URL(req.url, "http://127.0.0.1").pathname);
    if (!file) {
      res.writeHead(404);
      res.end();
      return;
    }
    res.writeHead(200, { "content-type": file.type });
    res.end(file.body);
  });
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  base = `http://127.0.0.1:${server.address().port}`;
  const channel = process.env.PW_CHANNEL || (process.platform === "win32" ? "msedge" : "chrome");
  browser = await chromium.launch({ channel, headless: true });
});

after(async () => {
  await browser?.close();
  server?.close();
});

async function bundle(entry, modules) {
  const result = await esbuild.build({
    stdin: { contents: entry, loader: "jsx", resolveDir: ROOT, sourcefile: "entry.jsx" },
    bundle: true,
    write: false,
    format: "esm",
    platform: "browser",
    jsx: "automatic",
    define: { "process.env.NODE_ENV": '"development"' }, // React's dev build: its warnings fail the test
    logLevel: "silent",
    plugins: [{
      name: "recipes",
      setup(build) {
        build.onResolve({ filter: /^\.\// }, (args) => {
          if (args.path === "./guards.mjs") return { path: GUARDS_MJS };
          if (Object.hasOwn(modules, args.path)) return { path: args.path, namespace: "recipe" };
          return undefined;
        });
        build.onLoad({ filter: /.*/, namespace: "recipe" }, (args) => ({
          contents: modules[args.path], loader: "jsx", resolveDir: ROOT,
        }));
      },
    }],
  });
  return result.outputFiles[0].text;
}

// Builds the entry, serves it with the css, opens it and runs check(page). Any console error or page
// error fails the case unless it matches allowConsole.
async function runCase({ entry, modules = {}, css = "", reducedMotion = "no-preference", extra = {},
  allowConsole = [], permissions = [], clock = false }, check) {
  const js = await bundle(entry, modules);
  files.clear();
  files.set("/", { type: "text/html", body: "<!doctype html><html><head><meta charset=\"utf-8\">"
    + `<link rel="icon" href="data:,"><style>${css}</style></head><body><div id="root"></div>`
    + "<script type=\"module\" src=\"/case.js\"></script></body></html>" });
  files.set("/case.js", { type: "text/javascript", body: js });
  for (const [route, file] of Object.entries(extra)) files.set(route, file);
  const context = await browser.newContext({ reducedMotion, permissions });
  const page = await context.newPage();
  const errors = [];
  page.on("console", (m) => {
    if (m.type() === "error" && !allowConsole.some((re) => re.test(m.text()))) errors.push(m.text());
  });
  page.on("pageerror", (e) => errors.push(String(e)));
  try {
    if (clock) await page.clock.install();
    await page.goto(`${base}/`);
    await page.waitForFunction(() => window.__ready === true, null, { timeout: 10000 });
    await check(page);
    assert.deepEqual(errors, []);
  } finally {
    await context.close();
  }
}

const MOUNT = `import { createRoot } from "react-dom/client";
const root = createRoot(document.getElementById("root"));
`;
const MILESTONE = { id: "m-1", kind: "setup-complete", dedupe_key: "user-1:setup", occurred_at: "2026-12-16T10:00:00Z",
  celebrate: true };

describe("canvas-confetti milestone recipe (guards.md)", () => {
  const modules = () => ({ "./milestone-notice.jsx": recipe(GUARDS_MD, "export function MilestoneNotice", "jsx") });
  const entry = `${MOUNT}import { MilestoneNotice } from "./milestone-notice.jsx";
root.render(<MilestoneNotice response={{ meta: { milestone_unlocked: ${JSON.stringify(MILESTONE)} } }} />);
window.__ready = true;`;

  test("fires a confetti canvas and announces the milestone", async () => {
    await runCase({ entry, modules: modules() }, async (page) => {
      await page.waitForSelector("canvas", { state: "attached", timeout: 5000 });
      assert.equal(await page.textContent("p[aria-live=polite]"), "Setup complete");
    });
  });

  test("reduced motion: no canvas, the text still appears", async () => {
    await runCase({ entry, modules: modules(), reducedMotion: "reduce" }, async (page) => {
      await page.waitForFunction(() => document.querySelector("p")?.textContent === "Setup complete");
      await page.waitForTimeout(800);
      assert.equal(await page.locator("canvas").count(), 0);
    });
  });
});

describe("copy-to-clipboard microinteraction (snippets.md)", () => {
  test("a click shows the Copied status", async () => {
    const modules = { "./copy-link.jsx": recipe(SNIPPETS_MD, "export function CopyLink", "jsx") };
    const entry = `${MOUNT}import { CopyLink } from "./copy-link.jsx";
root.render(<CopyLink url="https://example.test/share" />);
window.__ready = true;`;
    await runCase({ entry, modules, permissions: ["clipboard-read", "clipboard-write"] }, async (page) => {
      await page.click("button");
      await page.waitForFunction(() => document.querySelector("[role=status]")?.textContent === "Copied");
      assert.equal(await page.textContent("[role=alert]"), "");
    });
  });
});

describe("Motion LazyMotion recipe (recipes.md)", () => {
  test("strict LazyMotion with m.div renders and settles visible", async () => {
    const modules = {
      "./site-config.js": SITE_CONFIG,
      "./easter-eggs-flag.js": recipe(RECIPES_MD, "export const EASTER_EGGS_ENABLED", "js"),
      "./motion-features.js": recipe(RECIPES_MD, "export default domAnimation", "js"),
      "./app.jsx": recipe(RECIPES_MD, "export function RevealCard", "jsx"),
    };
    const entry = `${MOUNT}import { App, RevealCard } from "./app.jsx";
root.render(<App><RevealCard><span id="card">Hello</span></RevealCard></App>);
window.__ready = true;`;
    await runCase({ entry, modules }, async (page) => {
      await page.waitForFunction(() => {
        const el = document.getElementById("card")?.parentElement;
        return el && getComputedStyle(el).opacity === "1";
      }, null, { timeout: 5000 });
    });
  });
});

describe("dotLottie hero recipe (guards.md)", () => {
  const lottie = JSON.stringify({ v: "5.7.4", fr: 30, ip: 0, op: 30, w: 64, h: 64, nm: "t", ddd: 0, assets: [],
    layers: [{ ddd: 0, ind: 1, ty: 4, nm: "r", sr: 1, ao: 0, ip: 0, op: 30, st: 0, bm: 0,
      ks: { o: { a: 0, k: 100 }, r: { a: 0, k: 0 }, p: { a: 0, k: [32, 32, 0] }, a: { a: 0, k: [0, 0, 0] },
        s: { a: 0, k: [100, 100, 100] } },
      shapes: [{ ty: "rc", nm: "rc", d: 1, s: { a: 0, k: [20, 20] }, p: { a: 0, k: [0, 0] }, r: { a: 0, k: 0 } },
        { ty: "fl", nm: "fl", c: { a: 0, k: [1, 0.8, 0, 1] }, o: { a: 0, k: 100 }, r: 1 }] }] });
  const extra = {
    "/wasm/dotlottie-player.wasm": { type: "application/wasm", body: fs.readFileSync(WASM) },
    "/anim.json": { type: "application/json", body: lottie },
  };
  // Records that the real player emitted load, through the listener the controller registers.
  const entry = (src) => `${MOUNT}import { DotLottie } from "@lottiefiles/dotlottie-web";
import { LottieHero } from "./lottie-hero.jsx";
const add = DotLottie.prototype.addEventListener;
const tracked = new WeakSet();
DotLottie.prototype.addEventListener = function (type, fn) {
  if (!tracked.has(this)) { tracked.add(this); add.call(this, "load", () => { window.__loaded = true; }); }
  return add.call(this, type, fn);
};
root.render(<LottieHero src="${src}" fallbackSrc="/still.png" fallbackAlt="Still frame" />);
window.__ready = true;`;
  const modules = () => ({ "./lottie-hero.jsx": recipe(GUARDS_MD, "export function LottieHero", "jsx") });

  test("loads the wasm player and the animation; the canvas stays shown", async () => {
    await runCase({ entry: entry("/anim.json"), modules: modules(), extra }, async (page) => {
      await page.waitForFunction(() => window.__loaded === true, null, { timeout: 10000 });
      assert.equal(await page.locator("img").count(), 0);
      assert.equal(await page.locator("canvas").getAttribute("hidden"), null);
    });
  });

  test("a missing animation falls back to the still image", async () => {
    await runCase({ entry: entry("/missing.json"), modules: modules(), extra, allowConsole: [RESOURCE_404, LOTTIE_404] },
      async (page) => {
        await page.waitForSelector("img[alt='Still frame']", { timeout: 10000 });
      });
  });
});

describe("AutoAnimate list recipe (guards.md)", () => {
  const entry = `${MOUNT}import { flushSync } from "react-dom";
import { TaskList } from "./task-list.jsx";
const animate = Element.prototype.animate;
window.__animations = 0;
Element.prototype.animate = function (...args) { window.__animations += 1; return animate.apply(this, args); };
const draw = (items) => flushSync(() => root.render(<TaskList items={items} />));
draw([{ id: "a", label: "First" }]);
window.__add = () => draw([{ id: "a", label: "First" }, { id: "b", label: "Second" }]);
window.__ready = true;`;
  const modules = () => ({ "./task-list.jsx": recipe(GUARDS_MD, "useAutoAnimate", "jsx") });

  test("animates an added item", async () => {
    await runCase({ entry, modules: modules() }, async (page) => {
      await page.evaluate(() => window.__add());
      await page.waitForFunction(() => window.__animations > 0, null, { timeout: 3000 });
      assert.equal(await page.locator("li").count(), 2);
    });
  });

  test("reduced motion: the item appears without animation", async () => {
    await runCase({ entry, modules: modules(), reducedMotion: "reduce" }, async (page) => {
      await page.evaluate(() => window.__add());
      await page.waitForTimeout(500);
      assert.equal(await page.locator("li").count(), 2);
      assert.equal(await page.evaluate(() => window.__animations), 0);
    });
  });
});

describe("Konami recipe (recipes.md)", () => {
  test("the code typed in order reveals the note", async () => {
    const modules = {
      "./site-config.js": SITE_CONFIG,
      "./easter-eggs-flag.js": recipe(RECIPES_MD, "export const EASTER_EGGS_ENABLED", "js"),
      "./use-konami.js": recipe(RECIPES_MD, "export function useKonami", "jsx"),
      "./konami-note.jsx": recipe(RECIPES_MD, "export function KonamiNote", "jsx"),
    };
    const entry = `${MOUNT}import { KonamiNote } from "./konami-note.jsx";
root.render(<KonamiNote />);
window.__ready = true;`;
    await runCase({ entry, modules }, async (page) => {
      for (const key of ["ArrowUp", "ArrowUp", "ArrowDown", "ArrowDown", "ArrowLeft", "ArrowRight", "ArrowLeft",
        "ArrowRight", "b", "a"]) await page.keyboard.press(key);
      await page.waitForFunction(() => document.querySelector("[role=status]")?.textContent.includes("secret"));
    });
  });
});

describe("toast recipe (snippets.md)", () => {
  const entry = `${MOUNT}import { Toast, useToast } from "./toast.jsx";
function Demo() {
  const toast = useToast();
  return (<><button type="button" id="notify" onClick={() => toast.show("Report exported")}>Notify</button>
    <Toast message={toast.message} onDismiss={toast.dismiss} /></>);
}
root.render(<Demo />);
window.__ready = true;`;
  const setup = () => ({
    modules: { "./toast.jsx": recipe(SNIPPETS_MD, "export function useToast", "jsx") },
    css: recipe(SNIPPETS_MD, "@keyframes toast-in", "css"),
  });

  test("announces, animates in, and clears itself after the timeout", async () => {
    await runCase({ entry, ...setup(), clock: true }, async (page) => {
      await page.click("#notify");
      await page.waitForFunction(() => document.querySelector("[role=status]")?.textContent.includes("Report exported"));
      assert.equal(await page.$eval(".toast", (el) => getComputedStyle(el).animationName), "toast-in");
      await page.clock.runFor(5001);
      await page.waitForFunction(() => !document.querySelector(".toast"));
      assert.equal(await page.locator("[role=status]").count(), 1); // the live region stays mounted
    });
  });

  test("reduced motion: no entry animation; Dismiss clears it", async () => {
    await runCase({ entry, ...setup(), reducedMotion: "reduce" }, async (page) => {
      await page.click("#notify");
      assert.equal(await page.$eval(".toast", (el) => getComputedStyle(el).animationName), "none");
      await page.click(".toast button");
      await page.waitForFunction(() => !document.querySelector(".toast"));
    });
  });
});

describe("haptic tap recipe (snippets.md)", () => {
  test("vibrates only when enabled and supported", async () => {
    const modules = { "./haptics.js": recipe(SNIPPETS_MD, "export function hapticTap", "js") };
    const entry = `import { hapticTap } from "./haptics.js";
window.__hapticTap = hapticTap;
const button = document.createElement("button");
button.id = "tap";
button.addEventListener("click", () => { window.__real = hapticTap({ enabled: true }); });
document.body.append(button);
window.__ready = true;`;
    await runCase({ entry, modules }, async (page) => {
      const result = await page.evaluate(() => {
        const calls = [];
        const nav = { vibrate: (ms) => { calls.push(ms); return true; } };
        return {
          off: window.__hapticTap({ enabled: false, nav }),
          on: window.__hapticTap({ enabled: true, nav }),
          unsupported: window.__hapticTap({ enabled: true, nav: {} }),
          calls,
        };
      });
      assert.deepEqual(result, { off: false, on: true, unsupported: false, calls: [10] });
      await page.click("#tap"); // the real navigator, inside a user gesture: no error, a boolean back
      assert.equal(typeof (await page.evaluate(() => window.__real)), "boolean");
    });
  });
});

describe("scroll-driven reveal recipe (guards.md)", () => {
  const entry = `document.getElementById("root").innerHTML = '<div class="reveal" id="r">Card</div>';
window.__ready = true;`;
  const css = () => recipe(GUARDS_MD, "animation-timeline: view()", "css");
  const animationName = (page) => page.$eval("#r", (el) => getComputedStyle(el).animationName);

  test("binds the reveal to the view timeline", async () => {
    await runCase({ entry, css: css() }, async (page) => {
      assert.equal(await animationName(page), "reveal-in");
    });
  });

  test("reduced motion: no scroll animation, content shown as is", async () => {
    await runCase({ entry, css: css(), reducedMotion: "reduce" }, async (page) => {
      assert.equal(await animationName(page), "none");
      assert.equal(await page.$eval("#r", (el) => getComputedStyle(el).opacity), "1");
    });
  });
});

describe("page transition recipe (guards.md)", () => {
  const entry = `import { swapView } from "./swap-view.js";
window.__swap = () => {
  const transition = swapView(() => { document.getElementById("root").textContent = "Page two"; });
  return transition === null ? "direct" : "transition";
};
window.__ready = true;`;
  const modules = () => ({ "./swap-view.js": recipe(GUARDS_MD, "export function swapView", "js") });

  test("uses a view transition when motion is allowed", async () => {
    await runCase({ entry, modules: modules() }, async (page) => {
      assert.equal(await page.evaluate(() => window.__swap()), "transition");
      await page.waitForFunction(() => document.getElementById("root").textContent === "Page two");
    });
  });

  test("reduced motion: swaps the view directly", async () => {
    await runCase({ entry, modules: modules(), reducedMotion: "reduce" }, async (page) => {
      const how = await page.evaluate(() => [window.__swap(), document.getElementById("root").textContent]);
      assert.deepEqual(how, ["direct", "Page two"]);
    });
  });
});

describe("swipe-to-dismiss gesture recipe (guards.md)", () => {
  const entry = `import { swipeToDismiss } from "./swipe.js";
const card = document.createElement("div");
card.id = "card";
card.style.cssText = "width:240px;height:80px;background:#fd0;touch-action:pan-y";
document.body.append(card);
window.__dismissed = 0;
window.__moves = [];
swipeToDismiss(card, { onDismiss: () => { window.__dismissed += 1; } });
card.addEventListener("pointermove", () => window.__moves.push(card.style.transform));
window.__ready = true;`;
  const modules = () => ({ "./swipe.js": recipe(GUARDS_MD, "export function swipeToDismiss", "js") });
  const drag = async (page, dx) => {
    const box = await page.locator("#card").boundingBox();
    const y = box.y + box.height / 2;
    await page.mouse.move(box.x + 60, y);
    await page.mouse.down();
    await page.mouse.move(box.x + 60 + dx, y, { steps: 5 });
    await page.mouse.up();
  };

  test("a long swipe dismisses, a short one does not, and the card follows the pointer", async () => {
    await runCase({ entry, modules: modules() }, async (page) => {
      await drag(page, 30);
      assert.equal(await page.evaluate(() => window.__dismissed), 0);
      await drag(page, 120);
      assert.equal(await page.evaluate(() => window.__dismissed), 1);
      assert.ok((await page.evaluate(() => window.__moves)).some((t) => t.startsWith("translateX(")));
      assert.equal(await page.$eval("#card", (el) => el.style.transform), "");
    });
  });

  test("reduced motion: the swipe still dismisses but the card does not move", async () => {
    await runCase({ entry, modules: modules(), reducedMotion: "reduce" }, async (page) => {
      await drag(page, 120);
      assert.equal(await page.evaluate(() => window.__dismissed), 1);
      assert.ok((await page.evaluate(() => window.__moves)).every((t) => t === ""));
    });
  });
});
