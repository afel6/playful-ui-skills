# FastAPI example: milestone hint on a completion response

## Contents
- [The app](#the-app)
- [How the hint behaves](#how-the-hint-behaves)
- [Several workers or instances](#several-workers-or-instances)
- [Client side](#client-side)
- [Tested with](#tested-with)

## The app

```python
import threading
from datetime import datetime, timezone
from typing import Annotated

from fastapi import Depends, FastAPI

app = FastAPI()

SETUP_DEDUPE_KEY = "setup-complete:v1"  # a fixed word key: never a user id, e-mail or free text

awarded: set = set()  # (user_id, dedupe_key) pairs already awarded
awarded_lock = threading.Lock()


def get_current_user() -> str:
    """Placeholder identity. Real apps plug in their own auth dependency here;
    never take the identity from a request header."""
    return "demo-user"


def claim_once(user_id: str, dedupe_key: str) -> bool:
    # Check and insert happen in ONE critical section, so two requests cannot both win.
    with awarded_lock:
        if (user_id, dedupe_key) in awarded:
            return False
        awarded.add((user_id, dedupe_key))
        return True


def utc_timestamp() -> str:
    # isoformat() would end in +00:00, which the contract refuses.
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


# A plain def runs in FastAPI's thread pool: concurrent requests are real
# threads, and the lock is what keeps the award to one.
@app.post("/api/v1/setup/complete")
def complete_setup(user_id: Annotated[str, Depends(get_current_user)]) -> dict:
    # Do the real work first (save the setup); award only after it succeeded.
    milestone = None
    if claim_once(user_id, SETUP_DEDUPE_KEY):
        milestone = {
            "id": "setup-complete",
            "kind": "setup-complete",
            "dedupe_key": SETUP_DEDUPE_KEY,
            "occurred_at": utc_timestamp(),
            "celebrate": True,
        }
    return {"data": {"setup_complete": True}, "meta": {"milestone_unlocked": milestone}}
```

## How the hint behaves

- It is optional and non-breaking: a client that ignores `meta` keeps working.
- It is `null` when nothing is new.
- It makes no outside call, so it adds no latency.
- `occurred_at` is taken once, when the pair is claimed.
- The payload holds no personal data and no free text; the client owns the words it shows.
- The milestone is awarded only after the completion itself succeeded.

## Several workers or instances

The in-memory set behind `threading.Lock` holds in ONE process only. With several workers or instances, put a unique constraint on `(user_id, dedupe_key)` in the store and insert the pair in the same transaction as the completion. A conflict means "already awarded", so `milestone_unlocked` is `null`.

```sql
CREATE TABLE milestone_awards (
  user_id     TEXT NOT NULL,
  dedupe_key  TEXT NOT NULL,
  occurred_at TIMESTAMP NOT NULL,
  UNIQUE (user_id, dedupe_key)
);

INSERT INTO milestone_awards (user_id, dedupe_key, occurred_at)
VALUES (:user_id, :dedupe_key, :occurred_at)
ON CONFLICT (user_id, dedupe_key) DO NOTHING;
```

Award only when one row was inserted.

## Client side

The client's seen-key check is the second line of defence. Hand the hint to the plugin skill `playful-ui-skills:playful-ui`: its guards validate the hint again, skip a `dedupe_key` already seen, honour reduced motion, and pair any motion with visible text or an ARIA announcement.

## Tested with

FastAPI 0.162.5 and httpx 0.29.0, through FastAPI's TestClient (Python 3.10 or later).
