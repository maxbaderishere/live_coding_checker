import json
from pathlib import Path
from typing import Any

import pytest

from judge.cli import PROBLEMS_DIR, main
from judge.compare import COMPARATORS
from judge.problem import ProblemError, load_problem
from judge.runner import SolutionLoadError, run_problem
from judge.structures import ListNode, TreeNode, build, dump
from judge.worker import CaseResult, Status


def judge(directory: Path, code: str, *cases: dict[str, Any], **config: Any) -> list[CaseResult]:
    (directory / "solution.py").write_text(code, encoding="utf-8")
    tests = {"entry": "f", "cases": cases, **config}
    (directory / "tests.json").write_text(json.dumps(tests), encoding="utf-8")
    return list(run_problem(load_problem(directory)))


def test_accepted_and_wrong_answer(tmp_path: Path) -> None:
    code = "class Solution:\n    def f(self, x):\n        print('dbg', x)\n        return abs(x)"
    good, bad = judge(tmp_path, code, {"args": [-2], "expected": 2}, {"args": [-3], "expected": -3})
    assert good.status is Status.PASSED
    assert good.stdout == "dbg -2\n"
    assert (bad.status, bad.actual) == (Status.WRONG, "3")


def test_timeout_and_crash_do_not_stop_remaining_cases(tmp_path: Path) -> None:
    code = """
import os
class Solution:
    def f(self, x):
        while x == 0:
            pass
        if x == 1:
            os._exit(1)
        return 10 // (x - 2)
"""
    cases = [{"args": [x], "expected": 10} for x in range(4)]
    results = judge(tmp_path, code, *cases, time_limit=0.5)
    assert [r.status for r in results] == [
        Status.TIMEOUT,
        Status.ERROR,
        Status.ERROR,
        Status.PASSED,
    ]
    assert "line 9" in results[2].error
    assert "ZeroDivisionError" in results[2].error
    assert "worker.py" not in results[2].error


def test_leetcode_code_works_without_imports(tmp_path: Path) -> None:
    code = """
class Solution:
    def f(self, lists: List[Optional[ListNode]]) -> Optional[ListNode]:
        heads = deque(node for node in lists if node)
        return heads[0] if heads else None
"""
    results = judge(
        tmp_path,
        code,
        {"args": [[[], [1, 2]]], "expected": [1, 2]},
        {"args": [[]], "expected": []},
    )
    assert [r.status for r in results] == [Status.PASSED, Status.PASSED]


def test_in_place(tmp_path: Path) -> None:
    code = "class Solution:\n    def f(self, nums):\n        nums.sort()"
    [result] = judge(tmp_path, code, {"args": [[2, 1]], "expected": [1, 2]}, kind="in_place")
    assert result.status is Status.PASSED


def test_class_problem(tmp_path: Path) -> None:
    code = """
class Counter:
    def __init__(self, start): self.value = start
    def add(self, n):
        self.value += n
        return self.value
"""
    case = {"ops": ["Counter", "add", "add"], "args": [[1], [2], [3]], "expected": [None, 3, 6]}
    [result] = judge(tmp_path, code, case, kind="class", entry="Counter")
    assert result.status is Status.PASSED


@pytest.mark.parametrize(
    ("code", "message"),
    [
        ("class Solution:\n    def f(self)\n", "SyntaxError"),
        ("x = 1", "нет класса Solution"),
        ("class Solution: pass", "нет метода f"),
        ("import os; os._exit(1)", "завершился"),
    ],
)
def test_broken_solution(tmp_path: Path, code: str, message: str) -> None:
    with pytest.raises(SolutionLoadError, match=message):
        judge(tmp_path, code, {"args": [], "expected": None})


@pytest.mark.parametrize(
    ("config", "message"),
    [
        ({"compare": "magic"}, "неизвестный compare"),
        ({"kind": "magic"}, "magic"),
        ({"time_limit": 0}, "time_limit"),
        ({"kind": "class"}, "одной длины"),
    ],
)
def test_invalid_tests_json(tmp_path: Path, config: dict[str, Any], message: str) -> None:
    with pytest.raises(ProblemError, match=message):
        judge(tmp_path, "", {"args": [], "expected": []}, **config)


@pytest.mark.parametrize(
    ("mode", "actual", "expected", "equal"),
    [
        ("exact", [1, 2], [2, 1], False),
        ("exact", 0.1 + 0.2, 0.3, True),
        ("unordered", [1, 2], [2, 1], True),
        ("unordered", [1, 1], [1], False),
        ("unordered", None, [], False),
        ("unordered_nested", [[2, 1], [3]], [[3], [1, 2]], True),
        ("unordered_nested", [1], [[1]], False),
        ("any_of", "aba", ["bab", "aba"], True),
        ("any_of", "abc", ["bab", "aba"], False),
    ],
)
def test_comparators(mode: str, actual: Any, expected: Any, equal: bool) -> None:
    assert COMPARATORS[mode](actual, expected) is equal


@pytest.mark.parametrize("values", [[], [1], [1, None, 2, 3], [5, 4, 7, 3, None, 2]])
def test_tree_round_trip(values: list[int | None]) -> None:
    assert dump(build(values, TreeNode), TreeNode) == values


def test_cyclic_list_is_reported() -> None:
    node = ListNode(1)
    node.next = node
    with pytest.raises(ValueError, match="цикл"):
        dump(node)


def test_cli_new_then_run(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["new", "demo", "solve"], tmp_path) == 0
    assert main(["new", "demo", "solve"], tmp_path) == 2
    assert main(["new", "../demo", "solve"], tmp_path) == 2
    assert main(["run"], tmp_path) == 0
    assert main(["run", "missing"], tmp_path) == 2
    assert "Accepted: пройдено 1 из 1" in capsys.readouterr().out


@pytest.mark.parametrize("directory", sorted(PROBLEMS_DIR.iterdir()), ids=lambda path: path.name)
def test_bundled_problem_is_valid(directory: Path) -> None:
    assert load_problem(directory).cases
