"""Command line: list, new, run."""

import argparse
import io
import json
import os
import re
import sys
from collections.abc import Sequence
from pathlib import Path

from judge.problem import Case, Kind, Problem, ProblemError, load_problem
from judge.runner import SolutionLoadError, run_problem
from judge.worker import CaseResult, Status

PROBLEMS_DIR = Path(__file__).resolve().parent.parent / "problems"
MAX_VALUE_LENGTH = 500

GREEN, RED, DIM = "32", "31", "2"

SOLUTION_TEMPLATE = """\
class Solution:
    def {entry}(self):
        pass
"""


def main(argv: Sequence[str] | None = None, problems_dir: Path = PROBLEMS_DIR) -> int:
    # The default Windows console encoding may not support check marks.
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(encoding="utf-8")

    args = _parser().parse_args(argv)
    try:
        if args.command == "list":
            return _list(problems_dir)
        if args.command == "new":
            return _new(problems_dir, args.name, args.method)
        return _run(problems_dir, args.name)
    except ProblemError as err:
        print(_paint(f"Error: {err}", RED))
        return 2


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m judge", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list", help="show all problems")
    new = commands.add_parser("new", help="create a problem template")
    new.add_argument("name", help="folder name, e.g. valid_anagram")
    new.add_argument("method", help="method name in Solution, e.g. isAnagram")
    run = commands.add_parser("run", help="check a solution")
    run.add_argument(
        "name", nargs="?", help="problem name; defaults to the most recently edited solution"
    )
    return parser


def _names(problems_dir: Path) -> list[str]:
    return sorted(path.parent.name for path in problems_dir.glob("*/tests.json"))


def _list(problems_dir: Path) -> int:
    for name in _names(problems_dir):
        print(name)
    return 0


def _new(problems_dir: Path, name: str, method: str) -> int:
    if not re.fullmatch(r"[\w-]+", name):
        raise ProblemError("a problem name may contain only letters, digits, _ and -")
    if not method.isidentifier():
        raise ProblemError(f"{method!r} is not a valid method name")
    directory = problems_dir / name
    if directory.exists():
        raise ProblemError(f"problem {name} already exists")
    tests = {"entry": method, "cases": [{"args": [], "expected": None}]}
    directory.mkdir(parents=True)
    (directory / "README.md").write_text(f"# {name}\n\nProblem statement.\n", encoding="utf-8")
    (directory / "solution.py").write_text(SOLUTION_TEMPLATE.format(entry=method), encoding="utf-8")
    (directory / "tests.json").write_text(json.dumps(tests, indent=2) + "\n", encoding="utf-8")
    print(f"Created: {directory}")
    return 0


def _run(problems_dir: Path, name: str | None) -> int:
    names = _names(problems_dir)
    if name is None:
        if not names:
            raise ProblemError("no problems yet, create one with the new command")
        name = max(names, key=lambda item: _modified(problems_dir / item / "solution.py"))
    elif name not in names:
        raise ProblemError(f"no problem named {name!r}, see: python -m judge list")

    problem = load_problem(problems_dir / name)
    print(f"{problem.name}\n")
    results: list[CaseResult] = []
    try:
        for case, result in zip(problem.cases, run_problem(problem)):
            results.append(result)
            _print_result(len(results), problem, case, result)
    except SolutionLoadError as err:
        print(_paint(f"Solution failed to load\n{err}", RED))
        return 1
    return _print_summary(results)


def _modified(path: Path) -> float:
    return path.stat().st_mtime if path.is_file() else 0.0


def _print_result(number: int, problem: Problem, case: Case, result: CaseResult) -> None:
    passed = result.status is Status.PASSED
    mark = _paint("✓", GREEN) if passed else _paint("✗", RED)
    time = _paint(f"{result.seconds * 1000:.1f} ms", DIM)
    print(f"{mark} Test {number}: {result.status}  {time}")
    if not passed:
        if problem.kind is Kind.CLASS:
            _print_field("Calls", ", ".join(case.ops))
        _print_field("Input", ", ".join(map(repr, case.args)))
        _print_field("Expected", repr(case.expected))
    if result.status is Status.WRONG:
        _print_field("Actual", result.actual)
    if result.error:
        _print_field("Error", result.error)
    if result.stdout:
        _print_field("print", result.stdout.rstrip())


def _print_field(label: str, value: str) -> None:
    if label != "Error" and len(value) > MAX_VALUE_LENGTH:
        value = value[:MAX_VALUE_LENGTH] + "…"
    separator = "\n" if "\n" in value else " "
    print(f"    {label}:{separator}" + value.replace("\n", "\n    "))


def _print_summary(results: list[CaseResult]) -> int:
    passed = sum(result.status is Status.PASSED for result in results)
    failed = next((r.status for r in results if r.status is not Status.PASSED), None)
    verdict, color = (Status.PASSED, GREEN) if failed is None else (failed, RED)
    print("\n" + _paint(f"{verdict}: passed {passed} of {len(results)}", color))
    return 0 if failed is None else 1


def _paint(text: str, code: str) -> str:
    if not sys.stdout.isatty() or "NO_COLOR" in os.environ:
        return text
    return f"\033[{code}m{text}\033[0m"
