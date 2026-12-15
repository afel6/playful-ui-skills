"""Shared helpers for the tests: repo paths, the four skill names and reads that fail with one clear line.

Standard library only. A file that is missing, a folder, unreadable or not UTF-8 raises AssertionError, so
unittest reports the test as failed with that line, never as an error.
"""
import json
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # loading a skill script must not leave __pycache__ in a skill folder
__unittest = True  # unittest leaves this module's frames out of failure tracebacks

ROOT = Path(__file__).resolve().parents[2]
SKILLS = ROOT / "skills"
SKILL_NAMES = ("playful-ui", "professional-microinteractions", "website-easter-eggs", "fastapi-milestones")


def rel(path):
    """The path relative to the repo root, with forward slashes; the path as given when it lies outside."""
    path = Path(path)
    try:
        return path.resolve().relative_to(ROOT).as_posix()
    except (ValueError, OSError):
        return str(path)


def read_text(path):
    """The file's text, decoded as UTF-8 with a leading BOM kept."""
    path = Path(path)
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise AssertionError(f"{rel(path)} is missing") from None
    except UnicodeDecodeError as error:
        raise AssertionError(f"{rel(path)} is not valid UTF-8 (byte {error.start})") from None
    except OSError as error:
        if os.path.isdir(path):
            raise AssertionError(f"{rel(path)} is a folder, not a file") from None
        raise AssertionError(f"{rel(path)} cannot be read: {error.strerror or type(error).__name__}") from None


def list_dir(path):
    """The folder's entries, sorted; a folder that cannot be listed is a failure with one line."""
    try:
        return sorted(Path(path).iterdir())
    except OSError as error:
        raise AssertionError(f"{rel(path)} cannot be listed: {error.strerror or type(error).__name__}") from None


def read_json(path):
    try:
        return json.loads(read_text(path))
    except json.JSONDecodeError as error:
        raise AssertionError(
            f"{rel(path)} is not valid JSON: {error.msg} at line {error.lineno} column {error.colno}") from None


def key_values(lines, where):
    """(keys in file order, {key: value}) of `key: value` lines; blank and `#` comment lines are skipped and
    matching quotes around a value are removed."""
    keys, values = [], {}
    for line in lines:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        key, sep, value = line.partition(":")
        if not sep or not key or key != key.strip():
            raise AssertionError(f"{where}: line is not 'key: value': {line!r}")
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        keys.append(key)
        values[key] = value
    return keys, values


def frontmatter(text, where="SKILL.md"):
    """(keys, values, body): line 1 is '---', the next '---' line closes the block, the body is every line after it."""
    lines = text.split("\n")
    if lines[0] != "---":
        raise AssertionError(f"{where} does not start with a '---' line")
    try:
        end = lines.index("---", 1)
    except ValueError:
        raise AssertionError(f"{where}: the frontmatter is never closed by a '---' line") from None
    keys, values = key_values(lines[1:end], where)
    return keys, values, "\n".join(lines[end + 1:])
