from collections import deque
from copy import deepcopy
import dis
from functools import cache
from pathlib import Path

from aoc_lib import CARDINAL_DIRECTIONS, GridBase, get_adjacent, solve_problem, direction_deltas


def parse_input(input_: str) -> GridBase[str]:
    return GridBase(input_)


INPUT = parse_input(Path('data/day9.txt').read_text())

TEST_INPUT = parse_input("""...#..
......
F...F.
L..7..
......
...#..""")

TEST_INPUT2 = parse_input("""..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........""")


TEST_INPUT3 = parse_input("""........
........
........
........
....|...
........
...J.-..
""")

TEST_INPUT4 = parse_input("""F-7
|#|
L-J""")

TRACE_MAPPINGS: dict[str, list[str]] = {
    'F': ['S', 'E'],
    '7': ['S', 'W'],
    'L': ['N', 'E'],
    'J': ['N', 'W'],
    '|': ['N', 'S'],
    '-': ['E', 'W'],
}

REVERSE_MAPPINGS = {
    'F': ['N', 'W'],
    '7': ['N', 'E'],
    'J': ['S', 'E'],
    'L': ['S', 'W'],
    '|': ['N', 'S'],
    '-': ['E', 'W'],
}

TRACE_TIMINGS: dict[str, int] = {
    '|': 2,
    '-': 3,
    'F': 5,
    '7': 7,
    'L': 11,
    'J': 13,
}

PAIRS = {
    'E': ['F', 'J', '-'],
    'W': ['7', 'L', '-'],
    'S': ['F', '7', '|'],
    'N': ['L', 'J', '|'],
}

REVERSED_DIRECTIONS = {
    'N': 'S',
    'S': 'N',
    'E': 'W',
    'W': 'E',
}

# https://www.reddit.com/r/adventofcode/comments/1ygn227/2026_day_9_part_1_clarification_if_youre_confused/


def get_timings(grid: GridBase[str], point: tuple[int, int]) -> int:
    if trace_timing := TRACE_TIMINGS.get(grid.get(point)):
        x, y = point
        return trace_timing * (1 + y + (1000 * x))
    return 0


def get_options(grid: GridBase[str], point: tuple[int, int]) -> dict[str, str]:
    options: dict[str, str] = {}
    for dir in CARDINAL_DIRECTIONS:
        if val := grid.get(get_adjacent(dir, point)):
            if val == '#':
                continue
            options[dir] = val
    return options


def get_value(options: dict[str, str]) -> str:
    # if len(options) != 2:
    #     return '.'
    dirs: list[str] = []
    for dir, val in options.items():
        if val == '.' or dir in REVERSE_MAPPINGS[val]:
            dirs.append(dir)
    if len(dirs) > 2:
        dirs = [dir for dir, val in options.items() if dir in dirs and val != '.']
    if len(options) > 2 and len(options) > len(dirs) and all(option == '.' for option in options.values()):
        return '.'
    if len(dirs) == 2:
        return next(node for node, val in TRACE_MAPPINGS.items() if sorted(dirs) == sorted(val))
    return '.'


def get_potential_values(options: dict[str, str]) -> list[str]:
    if (val := get_value(options)) != '.':
        return [val]
    dirs: list[str] = []
    for dir, val in options.items():
        if val == '.' or dir in REVERSE_MAPPINGS[val]:
            dirs.append(dir)
    return [node for node, val in TRACE_MAPPINGS.items() if any(dir in val for dir in dirs)]


def is_valid_connection(grid: GridBase[str], point: tuple[int, int], allow_dot: bool = False):
    disallowed = [None, '#']
    if not allow_dot:
        disallowed.append('.')
    connections = {
        dir: val for dir in CARDINAL_DIRECTIONS if (val := grid.get(get_adjacent(dir, point))) and val not in disallowed
    }
    if '.' in connections.values():
        return len([val == '.' or dir in REVERSE_MAPPINGS[val] for dir, val in connections.items()]) >= 2
    if len(connections) != 2:
        return False
    return all(dir in REVERSE_MAPPINGS[val] for dir, val in connections.items())


def is_valid_circuit(board: GridBase[str], traces: tuple[tuple[int, int]], all_used: bool = True) -> bool:
    seen: set[tuple[int, int]] = set()
    curr = traces[0]
    seen.add(curr)
    curr_val: str
    dir_from = TRACE_MAPPINGS[board[curr]][0] if traces[0] != (0, 0) else 'E'
    if all_used and '.' in board.values:
        return False
    while True:
        if (curr_val := board[curr]) in ['.', '#']:
            return False
        if not (dir := next(iter(dir for dir in TRACE_MAPPINGS[curr_val] if dir != dir_from), None)):
            return False
        curr = get_adjacent(dir, curr)
        if curr not in board:
            return False
        if curr in seen:
            return len(seen) == len(traces) if all_used else True
        seen.add(curr)
        dir_from = REVERSED_DIRECTIONS[dir]


def find_full_board(board: GridBase[str]) -> GridBase[str]:
    traces: tuple[tuple[int, int]] = tuple(point for point, val in board.items if val != '#')
    unmapped = [pt for pt, val in board.items if val == '.']
    queue = deque[tuple[GridBase[str], tuple[int,int]]]([(deepcopy(board), unmapped[5])])
    added = False
    while queue:
        check_board, next_point = queue.popleft()
        for option in TRACE_MAPPINGS:
            next_board = deepcopy(check_board)
            next_board.add_obstacle(next_point, option)
            if not is_valid_connection(next_board, next_point, True):
                continue
            next_board: GridBase[str] = find_traces(next_board)
            if is_valid_circuit(next_board, traces):
                return next_board
            if is_valid_circuit(next_board, (next_point,), False):
                continue
            # print(f'Pushing {option} to {next_point}')
            for pt in (get_adjacent(dir, next_point) for dir in REVERSE_MAPPINGS[option]):
                if not (val := next_board.get(pt)) or val != '.':
                    continue
                queue.append((next_board, pt))
                added = True
            if not added:
                queue.extend((next_board, pt) for pt, val in next_board.items if val == '.')
    else:
        print('Failed to fill the board!')
    return board


def find_traces(board: GridBase[str]) -> GridBase[str]:
    updated = 1
    point: tuple[int, int]
    count = 0
    for pt, val in zip(
        [(0, 0), (0, board.height - 1), (board.length - 1, 0), (board.length - 1, board.height - 1)],
        ['F', 'L', '7', 'J'],
    ):
        board.add_obstacle(pt, val)
    while updated > 0:
        count += 1
        updated = 0
        val: str
        for point, val in board.items:
            if val == '.':
                if (options := get_options(board, point)) and len(options) >= 2:
                    if (update := get_value(options)) != '.':
                        updated += 1
                        board.add_obstacle(point, update)
    return board


def solve(board: GridBase[str], full_board: bool = False) -> int:
    board = find_traces(board)
    if full_board:
        board = find_full_board(board)
    return sum(get_timings(board, point) for point in board.coordinates)


if __name__ == '__main__':
    part1_args = []
    expected_1 = [
        (50104, [TEST_INPUT4]),
        (327478, [TEST_INPUT3]),
        (290521, [TEST_INPUT]),
        (1853455, [TEST_INPUT2]),
    ]  # [(<answer>, [<input>, *part1_args])]
    func_1 = solve

    part2_args = []
    expected_2 = [(662985, [TEST_INPUT, True]),
                  (2663193, [TEST_INPUT2, True]),]  # [<answer>, [(<input>, *part2_args)]]
    func_2 = solve

    if expected_1:
        for idx, (e_total, e_params) in enumerate(expected_1):
            solve_problem(func_1, 1, (idx + 1, e_total), *e_params)
        solve_problem(func_1, 1, None, INPUT, *part1_args)

    if expected_2:
        for idx, (e_total, e_params) in enumerate(expected_2):
            solve_problem(func_2, 2, (idx + 1, e_total), *e_params)
        solve_problem(func_2, 2, None, INPUT, *part2_args)
