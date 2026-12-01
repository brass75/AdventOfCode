from collections import Counter
from collections.abc import Callable
from pathlib import Path

from aoc_lib import reduce, solve_problem


def parse_input(input_: str) -> list[int]:
    return [int(line) for line in input_.splitlines()]


INPUT: list[int] = parse_input(Path('data/day1.txt').read_text())

TEST_INPUT: list[int] = parse_input("""57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76""")


def solve(input_: list[int], least: bool = False) -> int:
    frequency = Counter(input_)
    common: list[tuple[int, int]] = frequency.most_common()[-3:] if least else frequency.most_common(3)
    return reduce(lambda a, b: a * b, (num for num, _ in common))


if __name__ == '__main__':
    part1_args: list[bool] = []
    expected_1: list[tuple[int, list[list[int]]]] = [(186276, [TEST_INPUT])]  # [(<answer>, [<input>, *part1_args])]
    func_1: Callable[[list[int], bool], int] = solve

    part2_args: list[bool] = [True]
    expected_2: list[tuple[int, list[list[int] | bool]]] = [
        (193050, [TEST_INPUT, True])
    ]  # [<answer>, [(<input>, *part2_args)]]
    func_2: Callable[[list[int], bool], int] = solve

    if expected_1:
        for idx, (e_total, e_params) in enumerate(expected_1):
            solve_problem(func_1, 1, (idx + 1, e_total), *e_params)
        solve_problem(func_1, 1, None, INPUT, *part1_args)

    if expected_2:
        for idx, (e_total, e_params) in enumerate(expected_2):
            solve_problem(func_2, 2, (idx + 1, e_total), *e_params)
        solve_problem(func_2, 2, None, INPUT, *part2_args)
