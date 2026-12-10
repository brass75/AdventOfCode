from heapq import heappop, heappush
from pathlib import Path

from aoc_lib import CARDINAL_DIRECTIONS, GridBase, get_all_adjacent, reduce, solve_problem


def parse_input(input_: str) -> list[GridBase[str]]:
    return [GridBase(region) for region in input_.split('\n\n')]


INPUT = parse_input(Path('data/day10.txt').read_text())

TEST_INPUT = parse_input("""###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################""")


def walk(grid: GridBase[str], start: tuple[int, int], endchar: str = 'S') -> int:
    seen: set[tuple[int, int]] = set()
    q: list[tuple[int, tuple[int, int]]] = [(0, start)]
    while q:
        steps, next_point = heappop(q)
        if grid[next_point] == endchar:
            return steps
        for step in get_all_adjacent(next_point, CARDINAL_DIRECTIONS):
            if step in seen or seen.add(step):
                continue
            if grid.get(step) in ['#', None]:
                continue
            heappush(q, (steps + 1, step))
    return -1


def solve_region(grid: GridBase[str]) -> int:
    return sum(walk(grid, start) for start in (pt for pt, val in grid.items if val == '@'))


def solve(regions: list[GridBase[str]]) -> int:
    return reduce(lambda x, y: x * y, map(solve_region, regions))


if __name__ == '__main__':
    part1_args = []
    expected_1 = [(48384, [TEST_INPUT])]  # [(<answer>, [<input>, *part1_args])]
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
