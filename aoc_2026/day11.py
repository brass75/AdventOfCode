from bisect import bisect_left
from collections.abc import Callable
from pathlib import Path
from typing import override

from aoc_lib import solve_problem

INF: int = 1 << 100


class Instruction:
    def __init__(self, instruction: str) -> None:
        self.value: int
        self.op: str
        self.cop: str = ''
        self.comparison: int = 0
        match instruction.removeprefix('acc = ').split():
            case [value, '-', 'acc']:
                self.value = int(value)
                self.op = '-'
            case ['acc', '+', value]:
                self.value = int(value)
                self.op = '+'
            case [value, '-', 'acc', 'if', 'acc', cop, comparison]:
                self.value = int(value)
                self.op = '-'
                self.cop = cop
                self.comparison = int(comparison)
            case ['acc', '+', value, 'if', 'acc', cop, comparison]:
                self.value = int(value)
                self.op = '+'
                self.cop = cop
                self.comparison = int(comparison)
            case _:
                raise ValueError(f'Invalid {instruction = }')
        self.instruction: str = instruction

    def compare(self, acc: int) -> bool:
        match self.cop:
            case '':
                return True
            case '<':
                return acc < self.comparison
            case '>':
                return acc > self.comparison
            case _:
                raise ValueError(f'Invalid comparison operator: {self.cop}\n{self.instruction}')

    def execute(self, acc: int) -> int:
        if not self.compare(acc):
            return acc
        return self.result(acc)

    def result(self, acc: int) -> int:
        return acc + self.value if self.op == '+' else self.value - acc

    def reverse_result(self, acc: int) -> int:
        return acc - self.value if self.op == '+' else -(self.value - acc)

    @override
    def __str__(self) -> str:
        return f'Instruction: {self.value = } {self.op = } {self.cop = } {self.comparison = }\n{self.instruction = }'

    @override
    def __repr__(self) -> str:
        return (
            f'{self.__class__.__name__}({self.instruction}, value={self.value}, op={self.op}, '
            f'cop={self.cop}, comparison={self.comparison})'
        )


def parse_input(input_: str) -> str:
    return input_


INPUT = parse_input(Path('data/day11.txt').read_text())

TEST_INPUT = parse_input("""acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359""")


def solve(instructions: str) -> int:
    acc = 2026
    for instruction in map(Instruction, instructions.splitlines()):
        acc = instruction.execute(acc)
    return acc


def merge(ranges: list[range]) -> list[range]:
    if len(ranges) <= 1:
        return ranges

    merged: list[range] = [ranges[0]]
    for r in ranges[1:]:
        if r.start <= merged[~0].stop:
            merged[~0] = range(merged[~0].start, max(merged[~0].stop, r.stop))
        else:
            merged.append(r)
    return merged


def solve2(instructions: str) -> int:
    ids: list[range] = [range(2026, 2027)]

    for line in reversed(instructions.splitlines()):
        parts = line.split(' ')[2:]

        match parts[:3]:
            case ['acc', '-', n]:

                def transform(x: int, n=int(n)) -> int:
                    return x + n
            case ['acc', '+', n]:

                def transform(x: int, n=int(n)) -> int:
                    return x - n
            case [n, '-', 'acc']:

                def transform(x: int, n=int(n)) -> int:
                    return -(x - n)
            case [n, '+', 'acc']:

                def transform(x: int, n=int(n)) -> int:
                    return x - n

        if len(parts) == 3:
            compare: Callable[..., bool] | None = None
        else:
            comp, val = parts[5], int(parts[6])

            if comp == '<':

                def compare(x, n=val):
                    return x < n
            else:

                def compare(x, n=val):
                    return x > n

        transformed: list[range] = []
        for rng in ids:
            prior = range(transform(rng.start), transform(rng.stop))
            if prior.stop < prior.start:
                prior = range(prior.stop + 1, prior.start + 1)

            if compare is None:
                transformed.append(prior)
                continue

            match (compare(rng.start), compare(rng.stop - 1)):
                case (False, False):
                    transformed.append(rng)
                case (False, True):
                    idx = bisect_left(rng, True, key=compare)
                    transformed.append(rng[:idx])
                case (True, False):
                    idx = bisect_left(rng, True, key=lambda x, f=compare: not f(x))
                    transformed.append(rng[idx:])

            if not len(prior):
                continue

            match (compare(prior.start), compare(prior.stop - 1)):
                case (True, True):
                    transformed.append(prior)
                case (False, True):
                    idx = bisect_left(prior, True, key=compare)
                    transformed.append(prior[idx:])
                case (True, False):
                    idx = bisect_left(prior, True, key=lambda x, f=compare: not f(x))
                    transformed.append(prior[:idx])

        ids = merge(sorted(transformed, key=lambda r: r.start))

    return sum(len(rng) for rng in ids)


if __name__ == '__main__':
    part1_args = []
    expected_1 = [(3545, [TEST_INPUT])]  # [(<answer>, [<input>, *part1_args])]
    func_1 = solve

    part2_args = []
    expected_2 = [(40, [TEST_INPUT])]  # [<answer>, [(<input>, *part2_args)]]
    func_2 = solve2

    if expected_1:
        for idx, (e_total, e_params) in enumerate(expected_1):
            solve_problem(func_1, 1, (idx + 1, e_total), *e_params)
        solve_problem(func_1, 1, None, INPUT, *part1_args)

    if expected_2:
        for idx, (e_total, e_params) in enumerate(expected_2):
            solve_problem(func_2, 2, (idx + 1, e_total), *e_params)
        solve_problem(func_2, 2, None, INPUT, *part2_args)
