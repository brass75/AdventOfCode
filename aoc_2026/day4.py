import re
from pathlib import Path

from aoc_lib import solve_problem


def parse_input(input_: str) -> list[str]:
    return input_.splitlines()


INPUT = parse_input(Path('data/day4.txt').read_text())

TEST_INPUT = parse_input("""rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???""")

TEST_INPUT2 = parse_input("""rro??
?g
?g???
??r?????
??g?
??
yy?v?o
???v
b?g??
?y??v?or
????r?o
??
?????
?r??v?r""")


def check_barcode(barcode: str) -> int:
    """
    Get the smallest length pattern that can be sent to the printer

    :param barcode: The mangled barcode
    :return: The length of the smallest barcode
    """
    # We need to loop over the first half because if we don't have a match by then there won't be one.
    # The range stop is `len(barcode) //2 + 2` because `//` is floor division - rounding down so add 1
    # to ensure that we handle that. The other 1 is becase the stop for `range` is not inclusive so we
    # wouldn't actuall hit the end point we want and would miss some cases.
    for n in range(1, len(barcode) // 2 + 2):
        check_code = barcode + '?' * (n - (len(barcode) % n))
        check = list(barcode[:n])
        if '?' not in check:
            # If there are no wildcards remaining, we can just use regex to check and see if we've found it.
            pattern = ''.join(f'[{c}?]' for c in check)
            if re.match(rf'^(?:{pattern})+$', check_code):
                return n
            continue
        for i, c in enumerate(barcode[n:]):
            # Can't use regex so we need to inspect characters.
            i %= n
            if c == check[i] or c == '?':
                continue
            if check[i] == '?':
                # If the check pattern has a wildcard here let's replace it with the actual letter needed.
                check[i] = c
                continue
            break
        else:
            return n
    return len(barcode)


def solve(barcodes: list[str], strip_lines: bool = False) -> int:
    if strip_lines:
        return check_barcode(''.join(barcodes))
    return sum(map(check_barcode, barcodes))


if __name__ == '__main__':
    part1_args = []
    expected_1 = [(16, [TEST_INPUT])]  # [(<answer>, [<input>, *part1_args])]
    func_1 = solve

    part2_args = [True]
    expected_2 = [(16, [TEST_INPUT2, True])]  # [<answer>, [(<input>, *part2_args)]]
    func_2 = solve

    if expected_1:
        for idx, (e_total, e_params) in enumerate(expected_1):
            solve_problem(func_1, 1, (idx + 1, e_total), *e_params)
        solve_problem(func_1, 1, None, INPUT, *part1_args)

    if expected_2:
        for idx, (e_total, e_params) in enumerate(expected_2):
            solve_problem(func_2, 2, (idx + 1, e_total), *e_params)
        solve_problem(func_2, 2, None, INPUT, *part2_args)
