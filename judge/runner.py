"""Запуск решения в отдельном процессе с ограничением времени на каждый тест."""

import multiprocessing
from collections.abc import Iterator

from judge.problem import Problem
from judge.worker import CaseResult, Status, work

LOAD_TIMEOUT = 15.0


class SolutionLoadError(Exception):
    """solution.py не удалось импортировать."""


def run_problem(problem: Problem) -> Iterator[CaseResult]:
    """Выдаёт результаты по порядку. После зависания или падения процесс запускается заново."""
    done = 0
    while done < len(problem.cases):
        for result in _run_process(problem, done):
            done += 1
            yield result


def _run_process(problem: Problem, first_case: int) -> Iterator[CaseResult]:
    context = multiprocessing.get_context("spawn")
    receiver, sender = context.Pipe(duplex=False)
    process = context.Process(target=work, args=(sender, problem, first_case), daemon=True)
    process.start()
    sender.close()
    try:
        try:
            if not receiver.poll(LOAD_TIMEOUT):
                raise SolutionLoadError("файл выполняется слишком долго: проверь код вне класса")
            load_error = receiver.recv()
        except (EOFError, OSError) as err:
            raise SolutionLoadError("процесс завершился при загрузке файла") from err
        if load_error is not None:
            raise SolutionLoadError(load_error)

        for _ in problem.cases[first_case:]:
            try:
                if not receiver.poll(problem.time_limit):
                    yield CaseResult(Status.TIMEOUT, seconds=problem.time_limit)
                    return
                result: CaseResult = receiver.recv()
            except (EOFError, OSError):
                yield CaseResult(Status.ERROR, error="процесс решения аварийно завершился")
                return
            yield result
    finally:
        process.kill()
        process.join()
        receiver.close()
