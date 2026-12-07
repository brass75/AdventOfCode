import math
from collections import defaultdict, deque
from pathlib import Path

from aoc_lib import solve_problem


def parse_input(input_: str) -> dict[int, set[int]]:
    nodes: defaultdict[int, set[int]] = defaultdict(set)
    for line in input_.splitlines():
        _node, _connections = line.split('-')
        node: int = int(_node)
        connections: list[int] = list(map(int, _connections.split(',')))
        nodes[node].update(connections)
        for connection in connections:
            nodes[connection].add(int(node))
    return dict(nodes)


INPUT: dict[int, set[int]] = parse_input(Path('data/day6.txt').read_text())

TEST_INPUT: dict[int, set[int]] = parse_input("""7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3""")


def solve(nodes: dict[int, set[int]]) -> int:
    needed_steps: int = int(math.sqrt(len(nodes)) // 2)
    steps = 0
    current: int = next(node for node, connections in nodes.items() if len(connections) == 2)
    prev: set[int] = set()
    while True:
        neighbors: set[int] = nodes[current] - prev
        current = next(iter(node for node in nodes if neighbors.issubset(nodes[node]) and node != current))
        prev = neighbors
        if (steps := steps + 1) == needed_steps:
            return current


def triangulate(node: int, refs: dict[int, tuple[tuple[int, int], dict[int, int]]]) -> set[tuple[int, int]]:
    """
    Triangulate the location of a given node.

    :param node: The node to find the position of
    :param refs: Known nodes and positions.
    :return: Set containing possible locations
    """
    coords: set[tuple[int, int]] = set()
    for (x, y), dist in refs.values():
        d: int = dist[node]
        c: set[tuple[int, int]] = set()
        for dx in range(d + 1):
            dy: int = d - dx
            c.add((x + dx, y + dy))
            c.add((x + dx, y - dy))
            c.add((x - dx, y + dy))
            c.add((x - dx, y - dy))
        if not coords:
            coords = c
        else:
            coords &= c
    return coords


def dist(node: int, nodes: dict[int, set[int]]) -> dict[int, int]:
    """Calculate the distance from one node to all other nodes"""
    dist: dict[int, int] = {node: 0}
    queue: deque[int] = deque([node])
    while queue:
        curr = queue.popleft()
        for nxt in nodes[curr]:
            if nxt in dist:
                continue
            dist[nxt] = dist[curr] + 1
            queue.append(nxt)
    return dist


def solve2(nodes: dict[int, set[int]], target: int, bases: dict[int, tuple[int, int]]) -> tuple[int, int]:
    refs: dict[int, tuple[tuple[int, int], dict[int, int]]] = {k: (v, dist(k, nodes)) for k, v in bases.items()}
    # At the beginning we have probably too few reference coordinates to find
    # the correct coordinate for the node 2026. In that case we iteratively
    # search for more valid reference coordinates until we have enough.
    while True:
        coords: set[tuple[int, int]] = triangulate(target, refs)
        if len(coords) == 1:
            break

        for node in nodes:
            if node in refs:
                continue
            coords = triangulate(node, refs)
            if len(coords) == 1:
                refs[node] = coords.pop(), dist(node, nodes)
                break
    return coords.pop()


if __name__ == '__main__':
    part1_args = []
    expected_1 = [(6, [TEST_INPUT])]  # [(<answer>, [<input>, *part1_args])]
    func_1 = solve

    part2_args = [2026, {1: (47, 30), 2: (29, 59), 3: (56, 35)}]
    expected_2 = [
        ((12, 22), [TEST_INPUT, 7, {1: (11, 20), 2: (10, 22), 3: (12, 20)}])
    ]  # [<answer>, [(<input>, *part2_args)]]
    func_2 = solve2

    if expected_1:
        for idx, (e_total, e_params) in enumerate(expected_1):
            solve_problem(func_1, 1, (idx + 1, e_total), *e_params)
        solve_problem(func_1, 1, None, INPUT, *part1_args)

    if expected_2:
        for idx, (e_total, e_params) in enumerate(expected_2):
            solve_problem(func_2, 2, (idx + 1, e_total), *e_params)
        solve_problem(func_2, 2, None, INPUT, *part2_args)
