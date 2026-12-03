from collections.abc import Generator
from pathlib import Path
from typing import Any

from aoc_lib import solve_problem, GridBase


def parse_input(input_: str) -> GridBase:
    return GridBase(input_)


INPUT = parse_input(Path('data/day3.txt').read_text())

TEST_INPUT = parse_input(""".##..
.##.#
.....
#.##.
..##.""")


TEST_INPUT2 = parse_input("""#.#.#
.....
#.#.#
.....
#.#.#""")


TEST_INPUT3 = parse_input("""#####
#####
#####
#####
#####""")


def has_squares(point: tuple[int, int], grid: GridBase) -> int:
    """
    Given a point in the grid, check to see if it is a part of a square.
    Only check to the right and down.

    :param point: The given point on the grid
    :param grid: The grid
    :return: Count of all squares for that point
    """

    def corners(pt: tuple[int, int], dist: int) -> tuple[tuple[int, int], ...]:
        x, y = pt
        return pt, (x + dist, y), (x + dist, y + dist), (x, y + dist)

    x, y = point

    max_distance = min(grid.length - x, grid.height - y) - 1
    return sum(
        all(grid[corner] == '#' for corner in corners(point, distance)) for distance in range(1, max_distance + 1)
    )


def rotated_squares(point: tuple[int, int], grid: GridBase) -> set[tuple[tuple[int, int]]]:
    """
    Given a point in the grid, check to see if it is part of a square that may or may not
    be aligned to the grid. Only check right and down.

    :param point: The given point on the grid
    :param grid: The grid
    :return: set containing the corners of all squares found.
    """

    def corners(pt: tuple[int, int], dist: int) -> Generator[tuple[tuple[int, int], ...]]:
        x, y = pt


def solve(grid: GridBase) -> int:
    return sum(has_squares(point, grid) for point in grid.coordinates)


if __name__ == '__main__':
    part1_args = []
    expected_1 = [
        (2, [TEST_INPUT]),
        (5, [TEST_INPUT2]),
        (30, [TEST_INPUT3]),
    ]  # [(<answer>, [<input>, *part1_args])]
    func_1 = solve

    part2_args = []
    expected_2 = []  # [<answer>, [(<input>, *part2_args)]]
    func_2 = solve

    if expected_1:
        for idx, (e_total, e_params) in enumerate(expected_1):
            solve_problem(func_1, 1, (idx + 1, e_total), *e_params)
        solve_problem(func_1, 1, None, INPUT, *part1_args)

    if expected_2:
        for idx, (e_total, e_params) in enumerate(expected_2):
            solve_problem(func_2, 2, (idx + 1, e_total), *e_params)
        solve_problem(func_2, 2, None, INPUT, *part2_args)
