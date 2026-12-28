"""Ways to compare a solution's answer with the expected one."""

import math
from collections.abc import Callable
from typing import Any

FLOAT_TOLERANCE = 1e-5


def exact(actual: Any, expected: Any) -> bool:
    """Exact match; floating-point numbers are compared with a tolerance."""
    if isinstance(actual, list) and isinstance(expected, list):
        return len(actual) == len(expected) and all(map(exact, actual, expected))
    if isinstance(expected, float) and isinstance(actual, (int, float)):
        return math.isclose(actual, expected, rel_tol=FLOAT_TOLERANCE, abs_tol=FLOAT_TOLERANCE)
    return bool(actual == expected)


def unordered(actual: Any, expected: Any) -> bool:
    """The order of top-level elements does not matter."""
    if not isinstance(actual, list):
        return False
    return exact(sorted(actual, key=repr), sorted(expected, key=repr))


def unordered_nested(actual: Any, expected: Any) -> bool:
    """Neither the order of groups nor the order inside them matters (3Sum, Group Anagrams)."""
    if not isinstance(actual, list) or not all(isinstance(group, list) for group in actual):
        return False
    return unordered(
        [sorted(group, key=repr) for group in actual],
        [sorted(group, key=repr) for group in expected],
    )


def any_of(actual: Any, expected: Any) -> bool:
    """expected holds a list of accepted answers; any of them passes."""
    return any(exact(actual, option) for option in expected)


COMPARATORS: dict[str, Callable[[Any, Any], bool]] = {
    "exact": exact,
    "unordered": unordered,
    "unordered_nested": unordered_nested,
    "any_of": any_of,
}
