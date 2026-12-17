# Professional microinteraction snippets

## Contents

- Press and hover feedback
- Visible focus ring
- Copy to clipboard confirmation
- Toggle saved confirmation
- Autosave status
- Skeleton placeholders
- Error cue
- Toast message
- Haptic tap
- Reduced-motion block
- Dashboards and dense tables

Every snippet here serves a task: it confirms an action, shows state or points at a mistake. None celebrates and none jokes. Pair it with the guidance in playful-ui-skills:professional-microinteractions.

## Press and hover feedback

*The full repository's copy of this file has the CSS for this step.*

- Keep each transition between 100 and 200 ms, and never past 500 ms.
- Animate transform and opacity only, and name the properties in the list.
- Gate hover behind `(hover: hover)` so touch screens do not get stuck states.

## Visible focus ring

*The full repository's copy of this file has the CSS for this step.*

- The ring appears at once. It needs no animation.
- Use `:focus-visible` so mouse clicks stay quiet and keyboard users always see where they are.

## Copy to clipboard confirmation

*The full repository's copy of this file has the JavaScript for this step.*

- Say "Copied" in text inside a status region; a color change alone is not enough.
- A rejected write clears "Copied" and never claims success: its failure text goes to an alert region, mounted from the start, and stays until the next copy answers.
- Clear the timer on unmount and before each new copy; a reply from an older click never overwrites a newer one.

## Toggle saved confirmation

*The full repository's copy of this file has the JavaScript for this step.*

- The switch moves at once; saves run one at a time in click order, and the latest save is confirmed, or the last saved value is restored and the alert says so.
- "Setting saved" clears from the status region after 2 s. The failure text goes to an alert region, mounted from the start, and stays until the next save answers, so its next step is not lost. Each result clears the pending timer, and so does unmounting.

## Autosave status

*The full repository's copy of this file has the JavaScript for this step.*

- The text carries the meaning; the check icon is hidden from assistive technology.
- On error the status line empties and the alert region below it, mounted from the start, shows the error with the next step.

## Skeleton placeholders

*The full repository's copy of this file has the CSS for this step.*

*The full repository's copy of this file has the JavaScript for this step.*

- The status line stays mounted outside the busy list and only its text changes, so screen readers announce the load.
- The pulse ends after 4.2 s; a wait longer than that shows progress text instead.
- Match the final layout so nothing jumps when data arrives.
- Render the skeleton only while the request is pending, with no artificial delay.
- Shimmer with opacity or transform only. The reduced-motion block below turns it off.

## Error cue

*The full repository's copy of this file has the CSS for this step.*

*The full repository's copy of this file has the JavaScript for this step.*

- Shake for about 300 ms at most, horizontally, on the field group only.
- Always show recovery copy that says what to fix; the text is the cue, the motion is optional.

## Toast message

Confirms a finished action whose result is not on screen ("Report exported"). One toast at a time: a newer one replaces the older one. The `role="status"` region stays mounted so each message is announced; the toast leaves after 5 s and always has a Dismiss button.

*The full repository's copy of this file has the JavaScript for this step.*

*The full repository's copy of this file has the CSS for this step.*

- Never put an error that needs action, or the only copy of important information, in a toast: it leaves by itself. Errors stay inline (see the error cue).
- Place the region with your layout; it holds one toast and never stacks them.

## Haptic tap

A 10 ms vibration that confirms a tap, behind a user setting that is off by default.

*The full repository's copy of this file has the JavaScript for this step.*

- Platform limits: the Vibration API works in Android browsers. iOS Safari has no the navigator's `vibrate` method, desktop hardware cannot vibrate, and Chromium ignores a call made before the user has interacted with the page. The helper returns `false` when the API is missing.
- Never the only feedback: pair it with a visible or announced change, because some users cannot feel it.
- The reduced-motion query does not cover vibration; the off-by-default setting does.

## Reduced-motion block

*The full repository's copy of this file has the CSS for this step.*

- Movement becomes an instant change or an opacity fade. The error text stays, so nothing is lost.

## Dashboards and dense tables

- No screen-entry animations on dashboards, and no row motion in dense tables; data should be readable the moment it loads.
- Keep interactions responsive: INP at or below 200 ms (research report, L457).
