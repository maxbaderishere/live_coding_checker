"""Код дочернего процесса: загружает решение и прогоняет на нём тесты."""

import bisect
import collections
import functools
import heapq
import importlib.util
import inspect
import io
import itertools
import math
import time
import traceback
import typing
from contextlib import redirect_stdout
from copy import deepcopy
from dataclasses import dataclass
from enum import StrEnum
from multiprocessing.connection import Connection
from pathlib import Path
from types import ModuleType
from typing import Any

from judge.compare import COMPARATORS
from judge.problem import Case, Kind, Problem
from judge.structures import ListNode, TreeNode, build, dump

MAX_TRACEBACK_FRAMES = 5

# Имена, доступные в решении без импорта, чтобы работал код, скопированный с LeetCode.
PRELUDE: dict[str, Any] = {
    **{name: getattr(typing, name) for name in ("Any", "Dict", "List", "Optional", "Set", "Tuple")},
    **{name: getattr(collections, name) for name in ("Counter", "defaultdict", "deque")},
    **{
        module.__name__: module
        for module in (bisect, collections, functools, heapq, itertools, math)
    },
    "cache": functools.cache,
    "lru_cache": functools.lru_cache,
    "inf": math.inf,
    "ListNode": ListNode,
    "TreeNode": TreeNode,
}


class Status(StrEnum):
    PASSED = "Accepted"
    WRONG = "Wrong Answer"
    ERROR = "Runtime Error"
    TIMEOUT = "Time Limit Exceeded"


@dataclass(frozen=True, slots=True)
class CaseResult:
    status: Status
    actual: str = ""
    error: str = ""
    stdout: str = ""
    seconds: float = 0.0


def work(connection: Connection, problem: Problem, first_case: int) -> None:
    """Отправляет ошибку загрузки (или None), затем по одному CaseResult на тест."""
    try:
        module = _load_solution(problem)
    except Exception as err:  # noqa: BLE001 - решение может бросить что угодно
        connection.send(_describe(err, problem.solution_path))
        return
    connection.send(None)
    for case in problem.cases[first_case:]:
        connection.send(_run_case(module, problem, case))


def _load_solution(problem: Problem) -> ModuleType:
    path = problem.solution_path
    spec = importlib.util.spec_from_file_location(f"solution_{problem.name}", path)
    if spec is None or spec.loader is None:
        raise ImportError(f"не удалось загрузить {path}")
    module = importlib.util.module_from_spec(spec)
    module.__dict__.update(PRELUDE)
    spec.loader.exec_module(module)

    class_name = problem.entry if problem.kind is Kind.CLASS else "Solution"
    if not hasattr(module, class_name):
        raise AttributeError(f"в solution.py нет класса {class_name}")
    if problem.kind is not Kind.CLASS and not hasattr(module.Solution, problem.entry):
        raise AttributeError(f"в классе Solution нет метода {problem.entry}")
    return module


def _run_case(module: ModuleType, problem: Problem, case: Case) -> CaseResult:
    stdout = io.StringIO()
    started = time.perf_counter()
    try:
        with redirect_stdout(stdout):
            if problem.kind is Kind.CLASS:
                actual = _call_class(getattr(module, problem.entry), case)
            else:
                actual = _call_method(module.Solution(), problem, case)
        seconds = time.perf_counter() - started
        passed = COMPARATORS[problem.compare](actual, case.expected)
    except Exception as err:  # noqa: BLE001 - решение может бросить что угодно
        error = _describe(err, problem.solution_path)
        return CaseResult(Status.ERROR, error=error, stdout=stdout.getvalue())
    status = Status.PASSED if passed else Status.WRONG
    return CaseResult(status, repr(actual), stdout=stdout.getvalue(), seconds=seconds)


def _call_method(solution: Any, problem: Problem, case: Case) -> Any:
    method = getattr(solution, problem.entry)
    hints = typing.get_type_hints(method)
    names = list(inspect.signature(method).parameters)
    arg_hints = [hints.get(name) for name in names]
    arg_hints += [None] * (len(case.args) - len(arg_hints))
    args = [build(deepcopy(arg), hint) for arg, hint in zip(case.args, arg_hints)]

    result = method(*args)
    if problem.kind is Kind.IN_PLACE:
        return dump(args[0], arg_hints[0])
    return dump(result, hints.get("return"))


def _call_class(cls: Any, case: Case) -> list[Any]:
    """Первая операция создаёт объект, остальные вызывают его методы (формат LeetCode)."""
    args = deepcopy(case.args)
    instance = cls(*args[0])
    calls = zip(case.ops[1:], args[1:], strict=True)
    return [None, *(dump(getattr(instance, name)(*call_args)) for name, call_args in calls)]


def _describe(err: Exception, solution_path: Path) -> str:
    """Трейсбек только из файла решения, без внутренностей тестировщика."""
    frames = [
        frame
        for frame in traceback.extract_tb(err.__traceback__)
        if frame.filename == str(solution_path)
    ]
    lines = traceback.format_list(frames[-MAX_TRACEBACK_FRAMES:])
    return "".join(lines + traceback.format_exception_only(err)).rstrip()
