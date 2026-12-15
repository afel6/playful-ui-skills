---
name: fastapi-milestones
description: Signals earned milestones from a FastAPI backend with an optional meta.milestone_unlocked hint in the API response when a user finishes setup. Covers the payload contract, server dedupe of milestone events per user so concurrent requests send it exactly once, an example endpoint and route, and a JSON checker that validates the hint before the client or frontend acts on it.
license: MIT
---

# FastAPI milestones

A FastAPI endpoint that completes something worth marking (setup finished, a first run done, a goal reached, a streak kept) adds one optional field to its normal response: `meta.milestone_unlocked`. The client decides whether and how to celebrate. This skill holds the contract for that field, the server rules that send it once, a checker for it and a runnable example. The celebration itself lives client-side in the `playful-ui-skills:playful-ui` skill.

## When to use

- A completion endpoint should tell the client that the user just earned a milestone.
- You define, review or test the milestone payload, or need to send it exactly once per user under concurrent requests.
- You want to check a saved response or a fixture against the contract.

## When not to use

- Sign-in, sign-up, sessions and other auth flows, payments, billing, checkout and payment webhooks: no milestone hint, ever.
- Error responses: a request that failed carries no milestone. Award only after the completion succeeded.
- Routine saves, edits and settings changes: those are not milestones (subtle task feedback belongs to `playful-ui-skills:professional-microinteractions`).
- A separate easter-egg endpoint such as `/api/v1/ui/easter-egg`: not used. Milestones travel only in `meta.milestone_unlocked`, and website easter eggs are client-side and opt-in (`playful-ui-skills:website-easter-eggs`).
- Anything that would slow the response or call another service to decide: the hint is computed from what the request already knows.

## The contract

`meta.milestone_unlocked` sits on the response to the request that completed the milestone. It is `null` (or absent) when nothing new was earned. It is optional and non-breaking: `data` keeps its schema, and a client that ignores `meta` keeps working.

When present it is an object with exactly these five keys:

| Key | Rule |
| --- | --- |
| `id` | string, full match of `^[a-z0-9][a-z0-9-]{0,63}$` |
| `kind` | one of `first-run-complete`, `setup-complete`, `goal-reached`, `streak`, `custom` |
| `dedupe_key` | string, full match of `^[A-Za-z0-9:_-]{1,128}$` |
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
2. Send it once per `(user_id, dedupe_key)`: check and record the pair in one atomic step. In one process, a set behind a `threading.Lock` with check and insert in one critical section is enough. With several workers or instances, put a unique constraint on `(user_id, dedupe_key)` in the store, insert and ignore a conflict, and send the hint only when a row was inserted.
3. Build `dedupe_key` from fixed words and typed ids, such as `goal-reached:42` or `setup-complete:v1`. A version suffix lets a redesigned milestone be earned again.
4. Take `occurred_at` once per request, in UTC, with `strftime("%Y-%m-%dT%H:%M:%S.%fZ")`. `isoformat()` ends in `+00:00`, which the contract refuses.
5. Take identity from your auth dependency, never from a request header. The example uses a stated placeholder.
6. Never block or slow the response for the hint, and never change `data` because of it.

The runnable app, the multi-worker note with its SQL and the client hand-off are in [references/fastapi-example.md](references/fastapi-example.md).

## Check a response or a fixture

```bash
python "${CLAUDE_SKILL_DIR}/scripts/milestone_check.py" response.json
python "${CLAUDE_SKILL_DIR}/scripts/milestone_check.py" response.json --json
python "${CLAUDE_SKILL_DIR}/scripts/milestone_check.py" --self-test
```

- Input: a response body (a top-level object with a `data` or `meta` key; only `meta.milestone_unlocked` is judged) or a bare milestone object. One leading UTF-8 byte-order mark is accepted.
- Exit 0: the contract holds, including a body with no hint. Exit 1: the hint breaks the contract, or the file is not plain JSON (not JSON, a duplicate key, `NaN` or `Infinity`). Exit 2: the file cannot be read or judged (missing, a folder, empty, not UTF-8, nested too deeply) or the command line is wrong.
- Output: one `ok:` line, or one `invalid:` line per problem, or one `error:` line on stderr. Values from the file are never echoed (a key name it reports is escaped and cut at 64 characters), and non-ASCII is escaped, so a Windows console never fails. `--json` prints `{"ok", "input", "problems"}`; `--self-test` runs built-in cases and prints one line.
- Standard library only, Python 3.10 or later.

## Client hand-off

The hint is a suggestion, not a command. Before anything moves, the client runs the guards of `playful-ui-skills:playful-ui`: they validate the hint again with the same rules, skip a `dedupe_key` already seen on this device (the second line of defence after the server), honour `prefers-reduced-motion`, celebrate only when `celebrate` is `true`, rate-limit and allow dismissal. Any motion is paired with visible text or an ARIA live announcement, so the milestone is never conveyed by motion alone.

## Compatibility

The example is run by a test through FastAPI's TestClient with FastAPI 0.162.5 and httpx 0.29.0. The example and the checker need Python 3.10 or later; the checker uses the standard library only.

## Before you finish

- The hint is attached only to a successful completion response; auth, payment and error responses carry none.
- `milestone_check.py` passes on a real response from your endpoint, and a repeat request returns `null`.
- The award is atomic per `(user_id, dedupe_key)`; several workers or instances rely on a unique constraint in the store.
- No personal data and no free text in the payload.
- The client goes through the `playful-ui-skills:playful-ui` guards, with a reduced-motion path and text alongside any motion.

## Files

- [references/fastapi-example.md](references/fastapi-example.md): the example app, how the hint behaves, the multi-worker note and the client side.
- `${CLAUDE_SKILL_DIR}/scripts/milestone_check.py`: checks a response body or a milestone object against the contract. `--json` prints JSON and `--self-test` runs its built-in cases. Standard library only, no network.
