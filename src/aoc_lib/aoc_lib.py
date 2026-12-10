import time
import tracemalloc
from collections.abc import Callable
from functools import wraps
from typing import Any, TypeVar

T = TypeVar('T')


def timed_call(func: Callable[..., int]) -> Callable[..., tuple[int, float]]:
    def time_func(*args: tuple[Any], **kwargs: dict[str, Any]):
        start = time.time()
        rc = func(*args, **kwargs)
        return rc, time.time() - start

    return time_func


@timed_call
def _solve_problem(func: Callable[..., int], *args: tuple[Any, ...], **kwargs: dict[str, Any]) -> int:
    return func(*args, **kwargs)


def solve_problem(
    func: Callable[..., int],
    part: int,
    test_data: tuple[int, Any] | None,
    *args: tuple[Any],
    **kwargs: dict[str, Any],
):
    result, run_time = _solve_problem(func, *args, *kwargs)
    test_string = ''
    if test_data:
        test, expected = test_data
        assert result == expected, f'Test {test} for part {part} failed: {expected=} {result=} {run_time=}'
        test_string = f' [test {test}]'
    print(f'Part {part}{test_string}: {result} [elapsed time: {run_time * 1000:.5f}ms]')


def mem_trace[T](func: Callable[..., T]):
    """Tracer decorator"""

    @wraps
    def wrapper(*args: tuple[Any, ...], **kwargs: dict[str, Any]) -> T:
        """Tracer Wrapper"""
        tracemalloc.start()
        rc = func(*args, **kwargs)
        current, peak = tracemalloc.get_traced_memory()
        print(f'Current memory usage for {func.__name__} is {current / 10**6}MB; Peak was {peak / 10**6}MB')
        tracemalloc.stop()
        return rc

    return wrapper
