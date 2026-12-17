# Opt-in website easter-egg examples

These illustrative examples are for marketing websites, landing pages and portfolios whose owners explicitly opted in. Adapt them to the site's existing configuration and components. Keep the opt-in disabled by default; do not add an opt-in setting on a site whose owner has not approved the feature.

## Opt-in flag

Derive one boolean from the site's existing configuration and use it in every recipe. Only the exact value `true` enables an egg:

*The full repository's copy of this file has the JavaScript for this step.*

## Konami code

Use one listener, attached only after opt-in. The listener ignores typing, modifiers and repeats, and never cancels normal keyboard behavior:

*The full repository's copy of this file has the JavaScript for this step.*

Render the result as text or through a mounted `aria-live="polite"` region. Keep the effect still under reduced motion, and provide Escape or a visible close control if it covers content.

## Logo secret

Preserve the expected single-click home navigation. Count only rapid clicks for the secret and cease counting during a cool-down:

*The full repository's copy of this file has the JavaScript for this step.*

Use the site's own link component. Do not call `preventDefault`; a single click must still navigate home. If each click loads a new document and resets the count, put the secret on a separate non-navigation control or omit it.

## Console greeting

Print one short, public-facing message once per page, only after opt-in. Never include stack details, paths, build numbers, keys or visitor data, and never log it from an error handler:

*The full repository's copy of this file has the JavaScript for this step.*

## Seasonal theme

Require an explicit start and end date. The start is inclusive and the end is exclusive. Keep theme application local to the already-loaded site and remove seasonal code after the window ends:

*The full repository's copy of this file has the JavaScript for this step.*

Supply valid `Date` values and an app-owned theme function. The theme must never block rendering or hide controls; provide a still variant for reduced motion.

## Motion on an opted-in site

Motion is appropriate only when the website opted in and CSS cannot meet the need. Use `m` with the lightweight animation features under `<MotionConfig reducedMotion="user">`. Use a dependency already present in the project, or bring in a pinned, reviewed version through the project's established dependency process with the user's approval:

*The full repository's copy of this file has the JavaScript for this step.*

Keep the flag check on the feature's rendering path. With opt-in disabled, content remains visible and the animation is not used. Animate opacity and transform values only; never hide content by default.
