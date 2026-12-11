from heapq import heappop, heappush
from multiprocessing.pool import ThreadPool
from pathlib import Path
from queue import PriorityQueue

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


def walk_all(
    grid: GridBase[str],
    starts: list[tuple[int, int]],
    ends: tuple[tuple[int, int], ...],
    distances: dict[tuple[int, int], int],
) -> int:
    q: PriorityQueue[tuple[int, int, int, tuple[tuple[int, int], ...]]] = PriorityQueue()
    q.put((0, 0, 0, tuple(starts)))
    i_count = 1
    seen: dict[tuple[tuple[int, int], ...], int] = {}
    while not q.empty():
        d, _, steps, positions = q.get()
        if positions == ends:
            return steps
        if positions in seen and steps > seen[positions]:
            continue
        steps += 1
        for direction in CARDINAL_DIRECTIONS:
            next_positions = tuple(
                next_pos if grid.get(next_pos) != '#' else pos
                for pos in positions
                if (next_pos := get_adjacent(direction, pos))
            )
            if next_positions == positions:
                continue
            d: int = steps + max(distances[pos] for pos in next_positions)
            if next_positions not in seen or steps < seen[next_positions]:
                seen[positions] = steps
                q.put((d, i_count, steps, next_positions))
                i_count += 1
    return -1


def build_map(grid: GridBase[str], start: tuple[int, int]) -> dict[tuple[int, int], int]:
    q: list[tuple[tuple[int, int], int]] = [(start, 0)]
    distances: dict[tuple[int, int], int] = {}
    while q:
        position, steps = q.pop()
        distances[position] = steps
        steps += 1
        for next_pos in get_all_adjacent(position, CARDINAL_DIRECTIONS):
            if next_pos not in distances and grid.get(next_pos) != '#':
                q.append((next_pos, steps))
    return distances


def run_region(region: GridBase[str]) -> int:
    distances: dict[tuple[int, int], int] = {}
    starts: list[tuple[int, int]] = [pt for pt, val in region.items if val == '@']
    ends: tuple[tuple[int, int], ...] = tuple(pt for pt, val in region.items if val == 'S')
    for end in ends:
        distances.update(build_map(region, end))

    rc: int = walk_all(region, starts, ends, distances)
    print('Finished walking a region')
    return rc


def solve2(regions: list[GridBase[str]]) -> int:
    print(f'There are {len(regions)} regions.')
    with ThreadPool(len(regions)) as pool:
        return reduce(lambda x, y: x * y, pool.map(run_region, regions))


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
