from functools import cache
from pathlib import Path

from aoc_lib import GridBase, solve_problem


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


# Test data for part 2

TEST_INPUT4 = parse_input("""..#....
....#..
.#....#
...#...
#....#.
..#....
....#..""")

TEST_INPUT5 = parse_input("""#.###
.##.#
##.##
.#.#.
.##.#""")


@cache
def corners(point: tuple[int, int], length: int) -> tuple[tuple[int, int], ...]:
    """
    Get the corners of a square given 1 corner and the length of a side.

    :param point: The coordinates of 1 the top, left corner.
    :param length: The length of a side of the square.
    :return: The 4 corners of the given square.
    """
    x, y = point
    return point, (x + length, y), (x + length, y + length), (x, y + length)


def has_squares(point: tuple[int, int], grid: GridBase) -> int:
    """
    Given a point in the grid, check to see how many squares it is a part of.
    Only check to the right and down.

    :param point: The given point on the grid
    :param grid: The grid
    :return: Count of all squares for that point
    """
    x, y = point
    max_distance = min(grid.length - x, grid.height - y) - 1
    return sum(
        all(grid[corner] == '#' for corner in corners(point, distance)) for distance in range(1, max_distance + 1)
    )


def rotated_squares(point: tuple[int, int], grid: GridBase) -> int:  # -> set[tuple[tuple[int, int], ...]:
    """
    Given a point in the grid, check to see how many squares it is a part of. Thse squares do not need to be aligned to
    the grid.

    :param point: The given point on the grid
    :param grid: The grid
    :return: Count of all unique squares found.
    """
    x, y = point
    max_distance = min(grid.length - x, grid.height - y)
    squares: set[tuple[tuple[int, int], ...]] = set()
    for distance in range(1, max_distance):
        p1, p2, p3, p4 = corners(point, distance)
        for offset in range(-distance, distance):
            nx2, ny2 = p2
            np2 = (nx2, ny2 + offset)
            if grid.get(np2) != '#':
                continue
            nx3, ny3 = p3
            np3 = (nx3 - offset, ny3 + offset)
            if grid.get(np3) != '#':
                continue
            nx4, ny4 = p4
            np4 = (nx4 - offset, ny4)
            if grid.get(np4) != '#':
                continue
            squares.add((p1, np2, np3, np4))
    return len(squares)


def solve(grid: GridBase, func=has_squares) -> int:
    return sum(func(point, grid) for point in grid.coordinates if grid[point] == '#')


if __name__ == '__main__':
    part1_args = []
    expected_1 = [
        (2, [TEST_INPUT]),
        (5, [TEST_INPUT2]),
        (30, [TEST_INPUT3]),
    ]  # [(<answer>, [<input>, *part1_args])]
    func_1 = solve

    part2_args = [rotated_squares]
    expected_2 = [
        (6, [TEST_INPUT4, rotated_squares]),
        (5, [TEST_INPUT5, rotated_squares]),
    ]  # [<answer>, [(<input>, *part2_args)]]
    func_2 = solve

    if expected_1:
        for idx, (e_total, e_params) in enumerate(expected_1):
            solve_problem(func_1, 1, (idx + 1, e_total), *e_params)
        solve_problem(func_1, 1, None, INPUT, *part1_args)

    if expected_2:
        for idx, (e_total, e_params) in enumerate(expected_2):
            solve_problem(func_2, 2, (idx + 1, e_total), *e_params)
        solve_problem(func_2, 2, None, INPUT, *part2_args)
