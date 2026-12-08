import re
from collections.abc import Generator
from pathlib import Path
from typing import Self, override

from aoc_lib import solve_problem


class Point:
    def __init__(
        self,
        x: int | None = None,
        y: int | None = None,
        *,
        offset: tuple[int, int, str] = (),
        between: tuple[str, str] = (),
        line: str = '',
    ) -> None:
        self._x: int | None = x
        self._y: int | None = y
        self._offset: tuple[int, int, str] = offset
        self._between: tuple[str, str] = between
        self._grid: dict[str, Self] = {}
        self.line: str = line

    @property
    def grid(self) -> dict[str, Self]:
        return self._grid

    @grid.setter
    def grid(self, value: dict[str, Self]):
        self._grid = value

    @property
    def x(self) -> int:
        if self._x:
            return self._x
        if self._between:
            self.between()
        elif self._offset:
            self.offset()
        return self._x

    @property
    def y(self) -> int:
        if self._y:
            return self._y
        if self._between:
            self.between()
        elif self._offset:
            self.offset()
        return self._y

    def __iter__(self) -> Generator[int]:
        yield self.x
        yield self.y

    def between(self):
        if not self.grid:
            raise ValueError('Grid has not been populated!')
        if not self._between:
            return
        p1, p2 = self._between
        p1 = self.grid[p1]
        p2 = self.grid[p2]
        x1, y1 = p1
        x2, y2 = p2
        x1, x2 = sorted([x1, x2])
        y1, y2 = sorted([y1, y2])

        self._x: int = x1 + ((x2 - x1) // 2)
        self._y: int = y1 + ((y2 - y1) // 2)

    def offset(self):
        if not self.grid:
            raise ValueError('Grid has not been populated!')
        if not self._offset:
            return
        x_offset, y_offset, other = self._offset
        x, y = self.grid[other]

        self._x: int = x + x_offset
        self._y: int = y + y_offset

    @override
    def __repr__(self) -> str:
        return f'{self.__class__.__name__}(x={self._x}, y={self._y}, offset={self._offset=}, between={self._between})'


def parse_input(input_: str) -> dict[str, Point]:
    points: dict[str, Point] = {}
    for line in input_.splitlines():
        if match := re.match(r'([A-Z]+) is at (\d+),(\d+)', line):
            point, x, y = match.groups()
            points[point] = Point(int(x), int(y), line=line)
        elif match := re.match(r'([A-Z]+) is ([-+]\d+),([-+]\d+) from ([A-Z]+)', line):
            point, x, y, other = match.groups()
            points[point] = Point(offset=(int(x), int(y), other), line=line)
        elif match := re.match(r'([A-Z]+) is between ([A-Z]+) and ([A-Z]+)', line):
            point, p1, p2 = match.groups()
            points[point] = Point(between=(p1, p2), line=line)
        else:
            raise ValueError(f'Failed to parse {line = }')
    for pt in points.values():
        pt.grid = points
    return points


INPUT = parse_input(Path('data/day7.txt').read_text())

TEST_INPUT = parse_input("""A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B""")


def solve(points: dict[str, Point], target: str) -> str:
    x, y = points[target]
    return f'{x},{y}'


def solve2(points: dict[str, Point], find: str) -> str:
    if find == 'skip':
        return '0,0'

    def get_complex(s: str) -> complex:
        return complex(*eval(s))

    zees = 'ZZZZZ'
    pivots = {}

    for line in [*open('data/day7.txt'), find]:
        match line.split():
            case a, _, _, c:
                evaluated = {a: 1, zees: get_complex(c)}  # at
            case a, _, c, _, b:
                evaluated = {a: 1, b: -1, zees: get_complex(c)}  # from
            case a, _, _, b, _, c:
                evaluated = {a: 2, b: -1, c: -1}  # between
            case (a,):
                evaluated = {a: -1}
            case _:
                raise ValueError('Invalid input')

        while (p := min(evaluated, default=zees)) < zees:
            pivot = pivots.setdefault(p, evaluated)
            evaluated = {
                q: v
                for q in evaluated | pivot
                if q != p and (v := evaluated.get(q, 0) - pivot.get(q, 0) * evaluated[p] / pivot[p])
            }
        if line == find:
            return f'{int(evaluated[zees].real)},{int(evaluated[zees].imag)}'


if __name__ == '__main__':
    part1_args = ['SHOVEL']
    expected_1 = [('10185,13797', [TEST_INPUT, *part1_args])]  # [(<answer>, [<input>, *part1_args])]
    func_1 = solve

    part2_args = ['X']
    expected_2 = [('0,0', [INPUT, 'skip'])]  # [<answer>, [(<input>, *part2_args)]]
    func_2 = solve2

    if expected_1:
        for idx, (e_total, e_params) in enumerate(expected_1):
            solve_problem(func_1, 1, (idx + 1, e_total), *e_params)
        solve_problem(func_1, 1, None, INPUT, *part1_args)

    if expected_2:
        for idx, (e_total, e_params) in enumerate(expected_2):
            solve_problem(func_2, 2, (idx + 1, e_total), *e_params)
        solve_problem(func_2, 2, None, INPUT, *part2_args)
