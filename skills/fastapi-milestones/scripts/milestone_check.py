#!/usr/bin/env python3
"""Check that a milestone object, or a response body carrying one, passes the milestone contract.

A milestone has exactly the keys id, kind, dedupe_key, occurred_at and celebrate. A top-level object with a "data"
or "meta" key is a response body: only meta.milestone_unlocked is judged (absent or null passes). Anything else is
judged as a milestone itself. Reads one local file; values from the file are never echoed in the output.

Usage:
  python milestone_check.py <file.json> [--json]
  python milestone_check.py --self-test
Exit 0: the contract holds. Exit 1: the file is JSON-like but breaks the contract (one "invalid:" line per problem,
or not JSON, a duplicate key, NaN/Infinity). Exit 2: the file cannot be read or judged (missing, a directory, empty,
not UTF-8, nested too deeply) or the command line is wrong; one "error:" line on stderr and nothing on stdout.
"""
from __future__ import annotations

import argparse
import datetime
import decimal
import io
import json
import os
import re
import sys

ID_PATTERN = re.compile(r"[a-z0-9][a-z0-9-]{0,63}")
DEDUPE_KEY_PATTERN = re.compile(r"[A-Za-z0-9:_-]{1,128}")
OCCURRED_AT_PATTERN = re.compile(
    r"([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{2}):([0-9]{2}):([0-9]{2})(?:\.[0-9]{1,6})?Z")
KINDS = frozenset({"first-run-complete", "setup-complete", "goal-reached", "streak", "custom"})
MILESTONE_KEYS = ("id", "kind", "dedupe_key", "occurred_at", "celebrate")
CONTROL_CHARACTERS = re.compile(r"[\x00-\x1f\x7f]")
BOM = b"\xef\xbb\xbf"
KEY_ECHO_LIMIT = 64
MESSAGE_LIMIT = 200
USAGE = "milestone_check.py <file.json> [--json] | milestone_check.py --self-test"


class InputError(Exception):
    """The input cannot be read or judged (exit 2)."""


class ContractError(Exception):
    """The input was read but is not acceptable JSON (exit 1)."""


class UsageError(Exception):
    """The command line is wrong (exit 2)."""


def _shown_key(key: str) -> str:
    """A key name from the file as a quoted, escaped string cut at KEY_ECHO_LIMIT characters."""
    return json.dumps(key[:KEY_ECHO_LIMIT]) + ("..." if len(key) > KEY_ECHO_LIMIT else "")


def _no_duplicates(pairs):
    seen = {}
    for key, value in pairs:
        if key in seen:
            raise ContractError(f"duplicate key {_shown_key(key)}")
        seen[key] = value
    return seen


def _reject_constant(name):
    raise ContractError(f"{name} is not allowed")


def decode_json(raw: bytes) -> object:
    """Bytes to a JSON value. Raises InputError (unreadable) or ContractError (not acceptable JSON)."""
    if raw == b"":
        raise InputError("the file is empty")
    if raw.startswith(BOM):
        raw = raw[len(BOM):]
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        raise InputError("the file is not UTF-8 text") from None
    try:
        return json.loads(text, object_pairs_hook=_no_duplicates, parse_constant=_reject_constant,
                          parse_int=decimal.Decimal)
    except RecursionError:
        raise InputError("the JSON is nested too deeply to check") from None
    except ValueError as err:
        raise ContractError("not JSON: " + (str(err).splitlines() or [""])[0][:MESSAGE_LIMIT]) from None


def _is_real_time(text: str) -> bool:
    parts = OCCURRED_AT_PATTERN.fullmatch(text).groups()
    try:
        datetime.datetime(*(int(part) for part in parts))
    except ValueError:
        return False
    return True


def _field_problem(key: str, value) -> str | None:
    """What is wrong with one present field, or None."""
    if key in ("id", "dedupe_key"):
        pattern = ID_PATTERN if key == "id" else DEDUPE_KEY_PATTERN
        if not (isinstance(value, str) and pattern.fullmatch(value)):
            return f"must be a string that fully matches ^{pattern.pattern}$"
    elif key == "kind":
        if not (isinstance(value, str) and value in KINDS):
            return "must be one of " + ", ".join(sorted(KINDS))
    elif key == "occurred_at":
        if not (isinstance(value, str) and OCCURRED_AT_PATTERN.fullmatch(value)):
            return "must be YYYY-MM-DDTHH:MM:SS[.1-6 digits]Z"
        if not _is_real_time(value):
            return "is not a real calendar date and time"
    elif type(value) is not bool:
        return "must be a JSON boolean (true or false)"
    return None


def milestone_problems(value, prefix: str = "") -> list[str]:
    """Problems of one milestone as "<path>: <what>"; prefix is "meta.milestone_unlocked." inside a body."""
    label = prefix[:-1] if prefix else "milestone"
    if not isinstance(value, dict):
        return [f"{label}: must be a JSON object"]
    problems = []
    for key in MILESTONE_KEYS:
        if key not in value:
            problems.append(f"{prefix}{key}: missing")
        elif (what := _field_problem(key, value[key])) is not None:
            problems.append(f"{prefix}{key}: {what}")
    for key in value:
        if key not in MILESTONE_KEYS:
            problems.append(f"{label}: unexpected key {_shown_key(key)}")
    return problems


def check_document(value) -> tuple[str, list[str]]:
    """("body" | "milestone", problems) for a decoded document."""
    if not (isinstance(value, dict) and ("data" in value or "meta" in value)):
        return "milestone", milestone_problems(value)
    if "meta" not in value:
        return "body", []
    meta = value["meta"]
    if not isinstance(meta, dict):
        return "body", ["meta: must be a JSON object"]
    if meta.get("milestone_unlocked") is None:
        return "body", []
    return "body", milestone_problems(meta["milestone_unlocked"], "meta.milestone_unlocked.")


def emit(text: str, stream=None) -> None:
    """Print one line, escaping non-ASCII (a cp1252 console never fails) and control characters (a newline in a
    path or argument never splits the line)."""
    ascii_text = text.encode("ascii", "backslashreplace").decode("ascii")
    print(CONTROL_CHARACTERS.sub(lambda found: "\\x%02x" % ord(found.group()), ascii_text), file=stream or sys.stdout)


def read_file(path: str) -> bytes:
    try:
        with open(path, "rb") as handle:
            return handle.read()
    except OSError as err:
        if isinstance(err, FileNotFoundError):
            reason = "no such file"
        elif isinstance(err, IsADirectoryError) or (isinstance(err, PermissionError) and os.path.isdir(path)):
            reason = "it is a directory"
        else:
            reason = err.strerror or type(err).__name__
        raise InputError(f"cannot read {path}: {reason}") from None


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        raise UsageError(f"{message}; usage: {USAGE}")


def parse_args(argv):
    parser = _Parser(prog="milestone_check.py", add_help=True)
    parser.add_argument("path", nargs="?")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test == (args.path is not None) or (args.self_test and args.json):
        parser.error("give one file (optionally with --json), or --self-test alone")
    return args


def _judge(path: str) -> tuple[str | None, list[str]]:
    raw = read_file(path)
    try:
        return check_document(decode_json(raw))
    except InputError as err:
        raise InputError(f"{path}: {err}") from None
    except ContractError as err:
        return None, [str(err)]


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, io.TextIOWrapper):
            stream.reconfigure(errors="backslashreplace")
    try:
        args = parse_args(argv)
        if args.self_test:
            return self_test()
        kind, problems = _judge(args.path)
    except UsageError as err:
        emit(f"error: {err}", sys.stderr)
        return 2
    except InputError as err:
        emit(f"error: {err}", sys.stderr)
        return 2
    if args.json:
        emit(json.dumps({"ok": not problems, "input": kind, "problems": problems}))
    elif problems:
        for problem in problems:
            emit(f"invalid: {problem}")
    else:
        emit("ok: " + ("response body" if kind == "body" else "milestone") + " passes the contract")
    return 1 if problems else 0


def self_test() -> int:
    """Built-in passing and failing cases; prints one summary line."""
    good = {"id": "first-run", "kind": "streak", "dedupe_key": "a:1",
            "occurred_at": "2026-01-02T03:04:05Z", "celebrate": True}
    body = {"data": 1, "meta": {"milestone_unlocked": good}}

    def bad(**change):
        return bool(milestone_problems({**good, **change}))

    def raises(error, raw):
        try:
            decode_json(raw)
        except error:
            return True
        return False

    dup = b'{"celebrate":1,"celebrate":true}'
    cases = [
        ("valid milestone", milestone_problems(good) == []),
        ("valid body", check_document(body) == ("body", [])),
        ("id trailing newline", bad(id="a\n")),
        ("kind unknown", bad(kind="other")),
        ("dedupe_key space", bad(dedupe_key="a b")),
        ("occurred_at Feb 30", bad(occurred_at="2026-02-30T00:00:00Z")),
        ("occurred_at second 60", bad(occurred_at="2026-01-01T00:00:60Z")),
        ("celebrate 1", bad(celebrate=1)),
        ("extra key", bool(milestone_problems({**good, "x": 1}))),
        ("empty object", len(milestone_problems({})) == 5),
        ("body milestone null", check_document({"meta": {"milestone_unlocked": None}}) == ("body", [])),
        ("body without meta", check_document({"data": 1}) == ("body", [])),
        ("meta null", check_document({"meta": None})[1] != []),
        ("duplicate key", raises(ContractError, dup)),
        ("NaN", raises(ContractError, b"NaN")),
        ("BOM accepted", decode_json(BOM + b"[]") == []),
        ("empty bytes", raises(InputError, b"")),
        ("not UTF-8", raises(InputError, b"\xff\xfe")),
    ]
    failed = [name for name, ok in cases if not ok]
    emit(f"self-test: {len(cases) - len(failed)} of {len(cases)} cases passed"
         + (f"; failed: {', '.join(failed)}" if failed else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
