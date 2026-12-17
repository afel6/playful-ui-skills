---
name: fastapi-milestones
description: Signals earned milestones from a FastAPI backend with an optional milestone_unlocked hint inside meta in the API response when a user finishes setup. Covers the payload contract, server dedupe of milestone events per user so concurrent requests send it exactly once, and manual review of the hint before the client or frontend acts on it.
license: MIT
---

# FastAPI milestones

A FastAPI endpoint that completes something worth marking (setup finished, a first run done, a goal reached, a streak kept) adds one optional field to its normal response: the `meta` object's `milestone_unlocked` field. The client decides whether and how to celebrate. This skill holds the contract for that field, the server rules that send it once and a reference example. The celebration itself lives client-side in the `playful-ui-skills:playful-ui` skill.

## When to use

- A completion endpoint should tell the client that the user just earned a milestone.
- You define, review or test the milestone payload, or need to send it exactly once per user under concurrent requests.
- You want to check a saved response or a fixture against the contract.

## When not to use

- Sign-in, sign-up, sessions and other auth flows, payments, billing, checkout and payment webhooks: no milestone hint, ever.
- Error responses: a request that failed carries no milestone. Award only after the completion succeeded.
- Routine saves, edits and settings changes: those are not milestones (subtle task feedback belongs to `playful-ui-skills:professional-microinteractions`).
- A separate easter-egg endpoint such as `/api/v1/ui/easter-egg`: not used. Milestones travel only in the `meta` object's `milestone_unlocked` field, and website easter eggs are client-side and opt-in (`playful-ui-skills:website-easter-eggs`).
- Anything that would slow the response or call another service to decide: the hint is computed from what the request already knows.

## The contract

The `meta` object's `milestone_unlocked` field sits on the response to the request that completed the milestone. It is `null` (or absent) when nothing new was earned. It is optional and non-breaking: `data` keeps its schema, and a client that ignores `meta` keeps working.

When present it is an object with exactly these five keys:

| Key | Rule |
| --- | --- |
| `id` | string of 1 to 64 lowercase ASCII letters, digits and hyphens, starting with a letter or digit (full match) |
| `kind` | one of `first-run-complete`, `setup-complete`, `goal-reached`, `streak`, `custom` |
| `dedupe_key` | string of 1 to 128 ASCII letters, digits, colons, underscores and hyphens (full match) |
| `occurred_at` | UTC time as `YYYY-MM-DDTHH:MM:SS`, optional `.` and 1 to 6 digits, then `Z`; a real calendar date and time (2026-02-30, hour 24 and second 60 fail; years 0001 to 9999) |
| `celebrate` | JSON `true` or `false`; never `1`, `0` or `"true"` |

- No other key, no missing key. Patterns are full matches: a trailing newline fails. Digits are ASCII `0-9` only; `T` and `Z` are uppercase.
- No personal data and no free text: no names, e-mail addresses or user ids in `id` or `dedupe_key`, no message strings. The client owns the words it shows.
- The JSON itself must be plain: a duplicate key anywhere, or a `NaN` or `Infinity` token, makes the response invalid.

```json
{
  "data": {"setup_complete": true},
  "meta": {
    "milestone_unlocked": {
      "id": "setup-complete",
      "kind": "setup-complete",
      "dedupe_key": "setup-complete:v1",
      "occurred_at": "2026-12-15T09:30:00.120000Z",
      "celebrate": true
    }
  }
}
```

## Server rules

1. Do the completion first; claim the milestone only after it succeeded, in the same transaction when the award is stored.
2. Send it once per `(user_id, dedupe_key)`: check and record the pair in one atomic step. In one process, a set behind a `threading` lock with check and insert in one critical section is enough. With several workers or instances, put a unique constraint on `(user_id, dedupe_key)` in the store, insert and ignore a conflict, and send the hint only when a row was inserted.
3. Build `dedupe_key` from fixed words and typed ids, such as `goal-reached:42` or `setup-complete:v1`. A version suffix lets a redesigned milestone be earned again.
4. Take `occurred_at` once per request, in UTC, with `strftime("%Y-%m-%dT%H:%M:%S.%fZ")`. `isoformat()` ends in `+00:00`, which the contract refuses.
5. Take identity from your auth dependency, never from a request header. The example uses a stated placeholder.
6. Never block or slow the response for the hint, and never change `data` because of it.

The illustrative endpoint, multi-worker note with its SQL and client hand-off are in the FastAPI example reference. Adapt the example to the app's existing authentication, persistence and response conventions.

## Review a response manually

Parse a response as JSON and inspect only the `meta` object's `milestone_unlocked` field (or inspect a bare milestone object). Confirm there are no duplicate keys or non-standard numeric values such as `NaN` or `Infinity`. If the hint is absent or `null`, no new milestone was signaled. Otherwise check that it is a plain object with exactly the five contract keys, the required types and patterns, a real UTC timestamp, no personal data, and no free text. Treat any mismatch as invalid; do not make a client-side celebration from it.

## Client hand-off

The hint is a suggestion, not a command. Before anything moves, the client manually validates the hint with the same rules, skips a `dedupe_key` already seen on this device (the second line of defence after the server), honours `prefers-reduced-motion`, celebrates only when `celebrate` is exactly `true`, rate-limits and allows dismissal. Any motion is paired with visible text or an ARIA live announcement, so the milestone is never conveyed by motion alone.

## Compatibility

The example shows the contract and transaction boundaries; adapt types, dependencies and tests to the versions already used by the project.

## Before you finish

- The hint is attached only to a successful completion response; auth, payment and error responses carry none.
- A response from the endpoint satisfies the contract, and a repeat request returns `null`.
- The award is atomic per `(user_id, dedupe_key)`; several workers or instances rely on a unique constraint in the store.
- No personal data and no free text in the payload.
- The client follows the manual checks in `playful-ui-skills:playful-ui`, with a reduced-motion path and text alongside any motion.

## Reference

- FastAPI example reference: an illustrative endpoint, how the hint behaves, the multi-worker note and the client side.
