from copy import deepcopy
from pathlib import Path

from aoc_lib import CARDINAL_DIRECTIONS, GridBase, get_adjacent, solve_problem


def parse_input(input_: str) -> GridBase:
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

def get_timings(grid: GridBase, point: tuple[int, int]) -> int:
    if trace_timing := TRACE_TIMINGS.get(grid.get(point)):
        x, y = point
        return trace_timing * (1 + y + (1000 * x))
    return 0


def get_options(grid: GridBase, point: tuple[int, int]) -> dict[str, str]:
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
    return[node for node, val in TRACE_MAPPINGS.items() if all(dir in val for dir in dirs)]


def is_valid_connection(grid: GridBase, point: tuple[int, int]):
    connections = {dir: val
                   for dir in CARDINAL_DIRECTIONS
                   if (val := grid.get(get_adjacent(dir, point))) and val not in ['.', '#']}
    if len(connections) != 2:
        return False
    return all(dir in REVERSE_MAPPINGS[val] for dir, val in connections.items())


def is_valid_circuit(board: GridBase, traces: list[tuple[int, int]]) -> bool:
    seen: set[tuple[int, int]] = set()
    curr = traces[0]
    seen.add(curr)
    dir_from = TRACE_MAPPINGS[board[curr]][0]
    while True:
        if not (dir := next(iter(dir for dir in TRACE_MAPPINGS[board[curr]] if dir != dir_from), None)):
            return False
        curr = get_adjacent(dir, curr)
        if curr in seen:
            return seen.intersection(traces) == seen
        seen.add(curr)
        dir_from = REVERSED_DIRECTIONS[dir]

def find_full_board(board: GridBase) -> GridBase:
    traces = [point for point, val in board.items if val != '#']
    queue = [deepcopy(board)]
    count = 1
    while queue:
        print(f'Iteration {count}')
        count += 1
        check_board = queue.pop()
        if not (next_point := next(iter(point for point, val in check_board.items if val == '.'), None)):
            print('Failed to find the next point.')
            if is_valid_circuit(check_board, traces):
                print("It's good!")
                return check_board
            continue
        print(f'Processing {next_point = }')
        for option in get_potential_values(get_options(check_board, next_point)):
            next_board = deepcopy(check_board)
            next_board.add_obstacle(next_point, option)
            queue.append(next_board)
    else:
        print('Failed to fill the board!')
    return board


def solve(board: GridBase, full_board: bool = False) -> int:
    updated = 1
    point: tuple[int, int]
    count = 0
    for pt, val in zip([(0,0), (0, board.height - 1), (board.length - 1, 0), (board.length - 1, board.height - 1)],
                       ['F', 'L', '7', 'J']):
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
    if full_board:
        board = find_full_board(board)
    return sum(get_timings(board, point) for point in board.coordinates)



if __name__ == '__main__':
    part1_args = []
    expected_1 = [(50104, [TEST_INPUT4]), (327478, [TEST_INPUT3]), (290521, [TEST_INPUT]), (1853455, [TEST_INPUT2])]  # [(<answer>, [<input>, *part1_args])]
    func_1 = solve

    part2_args = [True]
    expected_2 = [(50104, [TEST_INPUT4, True])]  # [<answer>, [(<input>, *part2_args)]]
    func_2 = solve

    if expected_1:
        for idx, (e_total, e_params) in enumerate(expected_1):
            solve_problem(func_1, 1, (idx + 1, e_total), *e_params)
        solve_problem(func_1, 1, None, INPUT, *part1_args)

    if expected_2:
        for idx, (e_total, e_params) in enumerate(expected_2):
            solve_problem(func_2, 2, (idx + 1, e_total), *e_params)
        solve_problem(func_2, 2, None, INPUT, *part2_args)
