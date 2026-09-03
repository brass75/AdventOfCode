import re
from collections import defaultdict
from collections.abc import Iterator
from copy import deepcopy
from pathlib import Path

from aoc_lib import solve_problem


def parse_input(input_: str) -> Iterator[tuple[dict[str, list[str]], dict[str, list[tuple[str, str]]]]]:
    bots = defaultdict(list)
    instructions = defaultdict(list)

    for line in input_.splitlines():
        if match := re.match(r'value\s(\d+).*?(\d+)', line):
            val, bot = match.groups()
            bots[int(bot)].append(int(val))
        else:
            bot, d1, v1, d2, v2 = re.match(r'bot\s(\d+).*?(output|bot)\s(\d+).*?(output|bot)\s(\d+)', line).groups()
            instructions[int(bot)].extend([(d1, int(v1)), (d2, int(v2))])

    while True:
        yield deepcopy(bots), deepcopy(instructions)


INPUT = parse_input(Path('data/day10.txt').read_text())

TEST_INPUT = parse_input("""value 5 goes to bot 2
bot 2 gives low to bot 1 and high to bot 0
value 3 goes to bot 1
bot 1 gives low to output 1 and high to bot 0
bot 0 gives low to output 2 and high to output 0
value 2 goes to bot 2""")


def solve(
    bots_and_instrunctions: Iterator[tuple[dict[int, list[str]], dict[int, list[tuple[str, str]]]]], search: list[int]
) -> tuple[int, int]:
    bot, instructions = next(bots_and_instrunctions)
    output = defaultdict(list)
    rc1 = rc2 = -1
    while bot:
        # Calling `dict(bot)` here because we need a copy so we can mutate during the iterations.
        for b, c in dict(bot).items():
            if len(c) != 2:
                continue
            lo, hi = sorted(bot.pop(b))
            if [lo, hi] == search:
                rc1 = b
            (d1, c1), (d2, c2) = instructions[b]
            eval(d1)[c1].append(lo)
            eval(d2)[c2].append(hi)
    rc2 = sum(output[0]) * sum(output[1]) * sum(output[2])
    return rc1, rc2


if __name__ == '__main__':
    part1_args = [[17, 61]]
    expected_1 = [
        (
            (0, 30),
            [
                TEST_INPUT,
                [3, 5],
            ],
        ),
        ((2, 30), [TEST_INPUT, [2, 5]]),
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
