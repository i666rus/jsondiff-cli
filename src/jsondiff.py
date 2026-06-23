"""Structural diff for two JSON documents.

The module walks both documents and records path based changes so callers
can print them or forward them as JSON.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Sequence


@dataclass(frozen=True)
class Difference:
    """A single structural change between two documents."""

    path: str
    kind: str
    left: Any = None
    right: Any = None

    def as_dict(self) -> dict[str, Any]:
        return {
            "path": self.path,
            "kind": self.kind,
            "left": self.left,
            "right": self.right,
        }

    def render(self) -> str:
        if self.kind == "added":
            return f"+ {self.path} = {format_value(self.right)}"
        if self.kind == "removed":
            return f"- {self.path} = {format_value(self.left)}"
        if self.kind == "type":
            return f"! {self.path}: {type_name(self.left)} -> {type_name(self.right)}"
        return f"~ {self.path}: {format_value(self.left)} -> {format_value(self.right)}"


def type_name(value: Any) -> str:
    """Return a JSON type name for a decoded value."""
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "bool"
    if isinstance(value, (int, float)):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        return "array"
    if isinstance(value, dict):
        return "object"
    return "unknown"


def format_value(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True)


def diff_documents(
    left: Any,
    right: Any,
    ignore_keys: Sequence[str] = (),
    path: str = "$",
) -> list[Difference]:
    """Return the list of differences rooted at path."""
    ignore = set(ignore_keys)
    if type_name(left) != type_name(right):
        return [Difference(path, "type", left, right)]
    if isinstance(left, dict):
        changes: list[Difference] = []
        for key in sorted(set(left) | set(right)):
            if key in ignore:
                continue
            child = f"{path}.{key}"
            if key not in left:
                changes.append(Difference(child, "added", None, right[key]))
            elif key not in right:
                changes.append(Difference(child, "removed", left[key], None))
            else:
                changes.extend(diff_documents(left[key], right[key], ignore, child))
        return changes
    if isinstance(left, list):
        changes = []
        for index in range(max(len(left), len(right))):
            child = f"{path}[{index}]"
            if index >= len(left):
                changes.append(Difference(child, "added", None, right[index]))
            elif index >= len(right):
                changes.append(Difference(child, "removed", left[index], None))
            else:
                changes.extend(diff_documents(left[index], right[index], ignore, child))
        return changes
    if left != right:
        return [Difference(path, "changed", left, right)]
    return []


def load_document(path: Path) -> Any:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise SystemExit(f"cannot read {path}: {exc.strerror}") from exc
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        raise SystemExit(f"invalid JSON in {path}: {exc.msg} (line {exc.lineno})") from exc


def parse_ignore_keys(raw: str) -> set[str]:
    return {part.strip() for part in raw.split(",") if part.strip()}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="jsondiff", description="Compare two JSON documents.")
    parser.add_argument("left", type=Path, help="baseline document")
    parser.add_argument("right", type=Path, help="candidate document")
    parser.add_argument("--ignore-keys", default="", help="comma separated object keys to skip")
    parser.add_argument("--json", action="store_true", dest="as_json", help="print changes as JSON")
    parser.add_argument("--quiet", action="store_true", help="print nothing, only set exit code")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    left = load_document(args.left)
    right = load_document(args.right)
    changes = diff_documents(left, right, parse_ignore_keys(args.ignore_keys))
    if not args.quiet:
        if args.as_json:
            print(json.dumps([item.as_dict() for item in changes], indent=2, ensure_ascii=False))
        else:
            for item in changes:
                print(item.render())
        if not changes:
            print("no differences")
    return 0 if not changes else 1


if __name__ == "__main__":
    sys.exit(main())
