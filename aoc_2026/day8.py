from pathlib import Path

from aoc_lib import solve_problem


def parse_input(input_: str) -> tuple[str, int, int]:
    params: dict[str, str] = {}
    for line in input_.splitlines():
        name, value = line.split(':')
        params[name.strip()] = value.strip()
    return params['Seed'], int(params['Password start']), int(params['Password length'])


INPUT = parse_input(Path('data/day8.txt').read_text())

TEST_INPUT = parse_input("""Seed: abcde
Password start: 60
Password length: 8""")


# This is the part 1 solution. While the part 2 solution also works, this is faster for the smaller problem space.
def generate_password(seed: str, start: int, length: int, n: int = 1) -> str:
    """
    Recursively generate_password

    :param seed: The seed phrase
    :param start: The starting point of the password (1 indexed)
    :param length: The length of the password
    :param n: Number of characters to work with
    :return: The generated password
    """
    # Since we need to start with 1 character we need to subtract 1 for proper indexing
    seed += seed[n - 1 : n + n - 1][::-1]
    if len(seed) >= start + length:
        # Because `start` is 1 indexed but our string is 0 indexed we need to subtract one from each side of the slice
        return seed[start - 1 : start + length - 1]
    return generate_password(seed, start, length, n=n + 1)


def solve(password_details: tuple[str, int, int]) -> str:
    return generate_password(*password_details)


# Part 2 solution
def find_stride(idx: int, strides: list[int]) -> int:
    """
    Find the index in the original seed for what the index actually is.
    Use a binary search for performance reasons.

    :param idx: Index to search for
    :param strides: List of strides where the index represents the character in the original seed and the value is the
                    position we're looking for
    :return: The index in the original seed
    """
    left, right = 1, len(strides) - 1
    res = None

    while True:
        if right - left <= 1:
            # If there is no effective difference we must have found it.
            res = left
            break

        # Find the mid-point to lower the search space
        middle = (left + right) // 2

        if strides[middle] == idx:
            # IF the mid-point in our iteration is what we're looking for we're done.
            res = middle
            break

        # Shift the search space in the appropriate direction
        if strides[middle] < idx:
            left = middle
        else:
            right = middle

    # Handle potential off by one areas with a final check to make sure we're not below the desired index.
    return res + 1 if strides[res] < idx else res


def char_at(seed: str, pos: int, strides: list[int]) -> str:
    """
    Get the character that belongs at the position

    :param seed: The seed phrase
    :param pos: The position we're looking for
    :param strides: The list of strides
    :return: The character at the position
    """
    # If what we're looking for is in the seed phrase we're done.
    if pos < len(seed):
        return seed[pos]

    # Get the index without the seed phrase
    post_idx = pos - len(seed)

    # Figure out what the index needs to be for the shifted index. If it's 1 we're good.
    if (curr := find_stride(post_idx, strides)) == 1:
        return seed[0]

    # Figure out what the next index we need to check is
    in_stride_idx = post_idx - strides[curr - 1] - 1
    original_idx = curr - in_stride_idx - 1

    # Try again with the updated index
    return char_at(seed, curr + original_idx - 1, strides)


def solve2(password_details: tuple[str, int, int], extension: int = 0) -> str:
    seed, start, length = password_details

    # Index 0 of the stride list is never used so it doesn't matter. Populate with 0 for the `while` loop.
    stride_list = [0]
    start += extension

    # Generate the list of strides
    i = 1
    while stride_list[~0] < start + length:
        # This is the part that I don't 100% understand. I'm not sure where these numbers come from.
        stride_list.append((i * (i + 1) // 2) - 1)
        i += 1

    return ''.join(char_at(seed, n, stride_list) for n in range(start - 1, start + length - 1))


if __name__ == '__main__':
    part1_args = []
    expected_1 = [('dceacbed', [TEST_INPUT])]  # [(<answer>, [<input>, *part1_args])]
    func_1 = solve

    part2_args = [100000000000000]
    expected_2 = [('edebcaac', [TEST_INPUT, *part2_args])]  # [<answer>, [(<input>, *part2_args)]]
    func_2 = solve2

    if expected_1:
        for idx, (e_total, e_params) in enumerate(expected_1):
            solve_problem(func_1, 1, (idx + 1, e_total), *e_params)
        solve_problem(func_1, 1, None, INPUT, *part1_args)

    if expected_2:
        for idx, (e_total, e_params) in enumerate(expected_2):
            solve_problem(func_2, 2, (idx + 1, e_total), *e_params)
        solve_problem(func_2, 2, None, INPUT, *part2_args)
