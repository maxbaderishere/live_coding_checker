"""Loads a problem from disk and validates its tests.json."""

import json
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Any

from judge.compare import COMPARATORS

DEFAULT_TIME_LIMIT = 2.0


class ProblemError(Exception):
    """The problem is missing or its description is invalid."""


class Kind(StrEnum):
    FUNCTION = "function"  # checks the return value of Solution.<entry>
    IN_PLACE = "in_place"  # checks the modified first argument
    CLASS = "class"  # checks a sequence of calls on the <entry> class


@dataclass(frozen=True, slots=True)
class Case:
    args: list[Any]
    expected: Any
    ops: list[str]


@dataclass(frozen=True, slots=True)
class Problem:
    directory: Path
    entry: str
    kind: Kind
    compare: str
    time_limit: float
    cases: list[Case]

    @property
    def name(self) -> str:
        return self.directory.name

    @property
    def solution_path(self) -> Path:
        return self.directory / "solution.py"


def load_problem(directory: Path) -> Problem:
    path = directory / "tests.json"
    if not path.is_file():
        raise ProblemError(f"file not found: {path}")
    if not (directory / "solution.py").is_file():
        raise ProblemError(f"file not found: {directory / 'solution.py'}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as err:
        raise ProblemError(f"{path}: invalid JSON: {err}") from err
    try:
        return _parse(directory, data)
    except KeyError as err:
        raise ProblemError(f"{path}: missing required field {err}") from err
    except (TypeError, ValueError, AttributeError) as err:
        raise ProblemError(f"{path}: {err}") from err


def _parse(directory: Path, data: dict[str, Any]) -> Problem:
    kind = Kind(data.get("kind", Kind.FUNCTION))
    compare = data.get("compare", "exact")
    if compare not in COMPARATORS:
        raise ValueError(f"unknown compare {compare!r}, available: {', '.join(COMPARATORS)}")
    time_limit = float(data.get("time_limit", DEFAULT_TIME_LIMIT))
    if time_limit <= 0:
        raise ValueError("time_limit must be greater than zero")
    cases = [_parse_case(number, raw, kind) for number, raw in enumerate(data["cases"], start=1)]
    if not cases:
        raise ValueError("cases is empty, add at least one test")
    return Problem(directory, data["entry"], kind, compare, time_limit, cases)


def _parse_case(number: int, raw: dict[str, Any], kind: Kind) -> Case:
    case = Case(args=raw["args"], expected=raw["expected"], ops=raw.get("ops", []))
    if not isinstance(case.args, list):
        raise TypeError(f"test {number}: args must be a list of arguments")
    if kind is Kind.IN_PLACE and not case.args:
        raise ValueError(f"test {number}: in_place needs at least one argument")
    if kind is Kind.CLASS and not (
        case.ops and len(case.ops) == len(case.args) == len(case.expected)
    ):
        raise ValueError(f"test {number}: ops, args and expected must have the same length")
    return case
