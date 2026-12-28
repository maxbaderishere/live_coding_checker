"""Загрузка задачи с диска и проверка её tests.json."""

import json
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Any

from judge.compare import COMPARATORS

DEFAULT_TIME_LIMIT = 2.0


class ProblemError(Exception):
    """Задача не найдена или описана с ошибкой."""


class Kind(StrEnum):
    FUNCTION = "function"  # проверяется возвращаемое значение Solution.<entry>
    IN_PLACE = "in_place"  # проверяется изменённый первый аргумент
    CLASS = "class"  # проверяется последовательность вызовов класса <entry>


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
        raise ProblemError(f"не найден файл {path}")
    if not (directory / "solution.py").is_file():
        raise ProblemError(f"не найден файл {directory / 'solution.py'}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as err:
        raise ProblemError(f"{path}: некорректный JSON: {err}") from err
    try:
        return _parse(directory, data)
    except KeyError as err:
        raise ProblemError(f"{path}: нет обязательного поля {err}") from err
    except (TypeError, ValueError, AttributeError) as err:
        raise ProblemError(f"{path}: {err}") from err


def _parse(directory: Path, data: dict[str, Any]) -> Problem:
    kind = Kind(data.get("kind", Kind.FUNCTION))
    compare = data.get("compare", "exact")
    if compare not in COMPARATORS:
        raise ValueError(f"неизвестный compare {compare!r}, доступны: {', '.join(COMPARATORS)}")
    time_limit = float(data.get("time_limit", DEFAULT_TIME_LIMIT))
    if time_limit <= 0:
        raise ValueError("time_limit должен быть больше нуля")
    cases = [_parse_case(number, raw, kind) for number, raw in enumerate(data["cases"], start=1)]
    if not cases:
        raise ValueError("список cases пуст, добавь хотя бы один тест")
    return Problem(directory, data["entry"], kind, compare, time_limit, cases)


def _parse_case(number: int, raw: dict[str, Any], kind: Kind) -> Case:
    case = Case(args=raw["args"], expected=raw["expected"], ops=raw.get("ops", []))
    if not isinstance(case.args, list):
        raise TypeError(f"тест {number}: args должен быть списком аргументов")
    if kind is Kind.IN_PLACE and not case.args:
        raise ValueError(f"тест {number}: для in_place нужен хотя бы один аргумент")
    if kind is Kind.CLASS and not (
        case.ops and len(case.ops) == len(case.args) == len(case.expected)
    ):
        raise ValueError(f"тест {number}: ops, args и expected должны быть одной длины")
    return case
