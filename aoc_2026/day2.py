from itertools import pairwise
from pathlib import Path

from aoc_lib import solve_problem


def parse_input(input_: str) -> str:
    return input_.strip()


INPUT = parse_input(Path('data/day2.txt').read_text())

TEST_INPUT = parse_input("""obbvb""")


INDEX_MAP: dict[str, int] = {c: i for i, c in enumerate('roygbv')}
REVERSE_INDEX: dict[int, str] = {v: k for k, v in INDEX_MAP.items()}


def get_steps(curr: int, next_color: int) -> int:
    """
    Get the number of steps from the current color to the next.

    :param curr: The current color
    :param next_color: The next color
    :return: The number of steps to get to the next color
    """
    if next_color == curr:
        return len(INDEX_MAP)
    if next_color > curr:
        return next_color - curr
    return len(INDEX_MAP) - (curr - next_color)


def get_next_index(code: list[str], curr: int) -> int:
    """
    Retrieves the next index for a given color.

    :param code: The list to search.
    :param curr: The integer value of the light to check.
    :return: The next index for that color or -1 if it is not found.
    """
    try:
        next_idx = code.index(REVERSE_INDEX[curr])
        return next_idx
    except ValueError:
        return -1


def solve2(program: str) -> int:
    """
    For part 2 we need to rearrange the program so that it will create the maximum number
    of steps. As in part 1, we start at red (0). We then proceed to find the next color that
    will maximuize the steps. Repeat until all steps have been taken.

    :param program: The program input
    :return: Maximized number of steps
    """
    code: list[str] = list(program)
    curr = candidate = 0
    idx = 0
    steps = 0
    # We can't use `enumerate` here because we are changing the list as we progress.
    # So just get the indices with a `range` and run that many iterations.
    for idx in range(len(code)):
        for _ in range(len(INDEX_MAP)):
            if (next_idx := get_next_index(code[idx:], candidate)) >= 0:
                index = idx + next_idx
                next_color = INDEX_MAP[code[index]]
                steps += get_steps(curr, next_color)
                code[index] = code[idx]
                curr = candidate = next_color
                break
            candidate = candidate - 1 if candidate > 0 else len(INDEX_MAP) - 1
    return steps


def solve(code: str) -> int:
    """
    For part 1 we need to determine how many steps the robot will take based on the program
    provided. We start at red (0) and then proceed according to the program to the next color
    counting the steps as we go.

    :param code: The program input.
    :return: Number of steps taken
    """
    return sum(get_steps(INDEX_MAP[curr], INDEX_MAP[next_color]) for curr, next_color in pairwise(['r', *code]))


if __name__ == '__main__':
    part1_args = []
    expected_1 = [(16, [TEST_INPUT]), (11, ['roygbv']), (30, ['vbgyor'])]  # [(<answer>, [<input>, *part1_args])]
    func_1 = solve

    part2_args = []
    expected_2 = [
        (32, ['rybryb']),
        (33, ['vrvbvg']),
        (55, ['groovyyoyo']),
    ]  # [<answer>, [(<input>, *part2_args)]]
    func_2 = solve2

    if expected_1:
        for idx, (e_total, e_params) in enumerate(expected_1):
            solve_problem(func_1, 1, (idx + 1, e_total), *e_params)
        solve_problem(func_1, 1, None, INPUT, *part1_args)

    if expected_2:
        for idx, (e_total, e_params) in enumerate(expected_2):
            solve_problem(func_2, 2, (idx + 1, e_total), *e_params)
        solve_problem(func_2, 2, None, INPUT, *part2_args)
