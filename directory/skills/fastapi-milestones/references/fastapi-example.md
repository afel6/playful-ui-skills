# FastAPI example: milestone hint on a completion response

## Contents
- The app
- How the hint behaves
- Several workers or instances
- Client side

## The app

*The full repository's copy of this file has the Python for this step.*

## How the hint behaves

- It is optional and non-breaking: a client that ignores `meta` keeps working.
- It is `null` when nothing is new.
- It makes no outside call, so it adds no latency.
- `occurred_at` is taken once, when the pair is claimed.
- The payload holds no personal data and no free text; the client owns the words it shows.
- The milestone is awarded only after the completion itself succeeded.

## Several workers or instances

The in-memory set behind a `threading` lock holds in ONE process only. With several workers or instances, put a unique constraint on `(user_id, dedupe_key)` in the store and insert the pair in the same transaction as the completion. A conflict means "already awarded", so `milestone_unlocked` is `null`.

*The full repository's copy of this file has the SQL for this step.*

Award only when one row was inserted.

## Client side

The client's seen-key check is the second line of defence. Follow `playful-ui-skills:playful-ui` to manually validate the hint again, skip a `dedupe_key` already seen, honour reduced motion, and pair any motion with visible text or an ARIA announcement.
