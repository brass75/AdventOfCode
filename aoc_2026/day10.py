from heapq import heappop, heappush
from pathlib import Path

from aoc_lib import CARDINAL_DIRECTIONS, GridBase, get_adjacent, get_all_adjacent, reduce, solve_problem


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

DISTANCE_SENTINEL = {}


def walk(
    grid: GridBase[str],
    start: tuple[int, int],
    endchar: str = 'S',
    distances: dict[tuple[int, int], int] = DISTANCE_SENTINEL,
) -> int:
    if distances is DISTANCE_SENTINEL:
        distances = {}
    q: list[tuple[int, tuple[int, int]]] = [(0, start)]
    while q:
        steps, next_point = heappop(q)
        distances[next_point] = steps
        if grid[next_point] == endchar:
            return steps
        for step in get_all_adjacent(next_point, CARDINAL_DIRECTIONS):
            if step in distances:
                continue
            if grid.get(step) in ['#', None]:
                continue
            heappush(q, (steps + 1, step))
    return -1


def solve_region(grid: GridBase[str]) -> int:
    return sum(walk(grid, start) for start in (pt for pt, val in grid.items if val == '@'))


def solve(regions: list[GridBase[str]]) -> int:
    return reduce(lambda x, y: x * y, map(solve_region, regions))


def walk_all(grid: GridBase[str]) -> int:

    def heuristic(state: tuple[int, ...]) -> int:
        return max(distance[pt] for pt in state)

    # Give each point in the grid a unique index - lower dictionary lookups by using list indices
    positions: dict[tuple[int, int], int] = {
        point: i for i, point in enumerate(pt for pt, val in grid.items if val != '#')
    }

    # Figure out the shortest distance to the correct end for each point in the grid. This is used for the heuristic.
    distance: list[int] = [-1] * len(positions)
    for pt, idx in positions.items():
        distance[idx] = walk(grid, pt)

    # Precompute transitions for every direction.
    moves: tuple[tuple[int, ...], ...] = tuple(
        tuple(positions.get(get_adjacent(direction, pos), i) for pos, i in positions.items())
        for direction in CARDINAL_DIRECTIONS
    )

    start_indices: tuple[int, ...] = tuple(positions[pos] for pos, val in grid.items if val == '@')
    h = heuristic(start_indices)

    # It's possible we might hit a state multiple times in a later one will actually have fewer steps because of the
    # heuristic.
    best: dict[tuple[int, ...], int] = {start_indices: 0}

    # The queue (or heap) has 4 fields in it:
    #   The sum of the heuristic (maximum distance to an end for all the positions) and number of steps taken. This is
    #       used solely by the heap algorithm and discarded. It will give us the theoretical shortest possibility each
    #       time.
    #   The heuristic value. This is used to determine if we've reached the end.
    #   The number of steps taken (the value we're looking for.)
    #   The group of positions to check
    queue: list[tuple[int, int, int, tuple[int, ...]]] = [(h, h, 0, start_indices)]

    while queue:
        _, h, steps, state = heappop(queue)

        # If the longest distance from a given point to the end is 0 that means they're all at the end.
        if h == 0:
            return steps

        steps += 1

        for move in moves:
            successor = tuple(move[p] for p in state)

            if successor == state or steps >= best.get(successor, float('inf')):
                continue

            best[successor] = steps

            nh = heuristic(successor)

            heappush(queue, (steps + nh, nh, steps, successor))
    return -1


def solve2(regions: list[GridBase[str]]) -> int:
    return reduce(lambda x, y: x * y, map(walk_all, regions))


if __name__ == '__main__':
    part1_args = []
    expected_1 = [(48384, [TEST_INPUT])]  # [(<answer>, [<input>, *part1_args])]
    func_1 = solve

    part2_args = []
    expected_2 = [(21 * 16 * 34, [TEST_INPUT])]  # [<answer>, [(<input>, *part2_args)]]
    func_2 = solve2

    if expected_1:
        for idx, (e_total, e_params) in enumerate(expected_1):
            solve_problem(func_1, 1, (idx + 1, e_total), *e_params)
        solve_problem(func_1, 1, None, INPUT, *part1_args)

    if expected_2:
        for idx, (e_total, e_params) in enumerate(expected_2):
            solve_problem(func_2, 2, (idx + 1, e_total), *e_params)
        solve_problem(func_2, 2, None, INPUT, *part2_args)
