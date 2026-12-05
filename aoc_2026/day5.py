import re
from collections import deque
from itertools import combinations_with_replacement, permutations
from pathlib import Path

from aoc_lib import solve_problem


def run_command(display: str, command: str) -> str:
    """
    Execute a command and update the display.

    :param display: The display's current setting
    :param command: The command to execute
    :return: The updated display
    """
    if command.isdigit():
        if display == '0':
            return command
        return display + command
    if match := re.match(r'([*/])(\d+)', command):
        op, val = match.groups()
        if op == '/':
            return str(int(display) // int(val))
        return str(int(display) * int(val))
    if match := re.match(r'(\d+)->(\d+)', command):
        a, b = match.groups()
        return re.sub(a, b, display)
    if command == 'oct':
        return oct(int(display)).removeprefix('0o')
    if command == 'bksp':
        return display[:~0] if len(display) > 1 else '0'
    raise RuntimeError(f'Unknown {command =}')


def parse_input(input_: str) -> list[str]:
    return [cmd.replace('[', '').replace(']', '') for cmd in input_.split()]


INPUT: list[str] = parse_input(Path('data/day5.txt').read_text())

TEST_INPUT: list[str] = parse_input("""[9] [*9] [/2] [1->9] [oct] [bksp]""")


def solve2(buttons: list[str], max_presses: bool = True) -> int:
    """
    BFS implementation for efficieny's sake. Solves both part 1 and 2.
    """
    outputs: dict[tuple[str, str], int] = {}
    max_count: int = 0
    q: deque[tuple[tuple[str, str], int]] = deque((('0', button), 0) for button in buttons)
    while q:
        next_command, count = q.popleft()
        new_display = run_command(*next_command)
        if len(new_display) > 4:
            continue
        count += 1
        if max_presses and count > 3:
            continue
        for button in buttons:
            next_group = new_display, button
            if next_group in outputs:
                continue
            max_count = max(count, max_count)
            outputs[next_group] = int(new_display)
            q.append((next_group, count))
    return sum(set(outputs.values()))


def solve(buttons: list[str]) -> int:
    """
    This was the original solution for part 1. Running it would be a heat death of the universe solution for part 2. The
    solution for part 2 works for part 1 and is faster so we'll use that for both but preserving this for posterity.
    """
    outputs: set[int] = set()
    for n in range(1, 4):
        for combo in combinations_with_replacement(buttons, r=n):
            for commands in permutations(combo):
                display = '0'
                for command in commands:
                    display = run_command(display, command)
                outputs.add(int(display))
    return sum(outputs)


if __name__ == '__main__':
    part1_args = []
    expected_1 = [(4268, [TEST_INPUT])]  # [(<answer>, [<input>, *part1_args])]
    func_1 = solve2

    part2_args = [False]
    expected_2 = [(35332647, [TEST_INPUT, False])]  # [<answer>, [(<input>, *part2_args)]]
    func_2 = solve2

    if expected_1:
        for idx, (e_total, e_params) in enumerate(expected_1):
            solve_problem(func_1, 1, (idx + 1, e_total), *e_params)
        solve_problem(func_1, 1, None, INPUT, *part1_args)

    if expected_2:
        for idx, (e_total, e_params) in enumerate(expected_2):
            solve_problem(func_2, 2, (idx + 1, e_total), *e_params)
        solve_problem(func_2, 2, None, INPUT, *part2_args)
