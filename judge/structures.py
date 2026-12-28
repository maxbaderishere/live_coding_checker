"""ListNode and TreeNode, and their conversion to and from the lists in tests.json."""

from __future__ import annotations

from collections import deque
from types import NoneType, UnionType
from typing import Any, Union, get_args, get_origin


class ListNode:
    def __init__(self, val: int = 0, next: ListNode | None = None) -> None:
        self.val = val
        self.next = next


class TreeNode:
    def __init__(
        self, val: int = 0, left: TreeNode | None = None, right: TreeNode | None = None
    ) -> None:
        self.val = val
        self.left = left
        self.right = right


def build(value: Any, hint: Any) -> Any:
    """Turns a JSON value into a solution argument based on the type annotation."""
    hint = _strip_optional(hint)
    if value is None:
        return None
    if hint is ListNode:
        return _build_list(value)
    if hint is TreeNode:
        return _build_tree(value)
    if get_origin(hint) is list and get_args(hint):
        return [build(item, get_args(hint)[0]) for item in value]
    return value


def dump(value: Any, hint: Any = None) -> Any:
    """Turns a solution's answer into a value comparable with JSON."""
    hint = _strip_optional(hint)
    if value is None:
        return [] if hint in (ListNode, TreeNode) else None
    if isinstance(value, ListNode):
        return _dump_list(value)
    if isinstance(value, TreeNode):
        return _dump_tree(value)
    if isinstance(value, (list, tuple)):
        item_hint = get_args(hint)[0] if get_origin(hint) is list and get_args(hint) else None
        return [dump(item, item_hint) for item in value]
    return value


def _strip_optional(hint: Any) -> Any:
    if get_origin(hint) in (Union, UnionType):
        options = [arg for arg in get_args(hint) if arg is not NoneType]
        if len(options) == 1:
            return options[0]
    return hint


def _build_list(values: list[int]) -> ListNode | None:
    head: ListNode | None = None
    for value in reversed(values):
        head = ListNode(value, head)
    return head


def _dump_list(head: ListNode) -> list[int]:
    values: list[int] = []
    seen: set[int] = set()
    node: ListNode | None = head
    while node is not None:
        if id(node) in seen:
            raise ValueError("the returned linked list contains a cycle")
        seen.add(id(node))
        values.append(node.val)
        node = node.next
    return values


def _build_tree(values: list[int | None]) -> TreeNode | None:
    """Builds a tree from its level-order traversal, as on LeetCode: [1, null, 2, 3]."""
    if not values or values[0] is None:
        return None
    root = TreeNode(values[0])
    parents = deque([root])
    rest = iter(values[1:])
    while parents:
        parent = parents.popleft()
        for side in ("left", "right"):
            value = next(rest, None)
            if value is not None:
                child = TreeNode(value)
                setattr(parent, side, child)
                parents.append(child)
    return root


def _dump_tree(root: TreeNode) -> list[int | None]:
    values: list[int | None] = []
    queue: deque[TreeNode | None] = deque([root])
    while queue:
        node = queue.popleft()
        if node is None:
            values.append(None)
            continue
        values.append(node.val)
        queue.extend((node.left, node.right))
    while values[-1] is None:
        values.pop()
    return values
