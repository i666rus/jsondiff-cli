"""Structural diff for two JSON documents."""

from __future__ import annotations

import json
from dataclasses import dataclass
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
