from pathlib import Path
import re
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


def check_barcode(barcode: str) -> int:
    """
    Get the smallest length pattern that can be sent to the printer

    :param barcode: The mangled barcode
    :return: The length of the smallest barcode
    """
    for n in range(1, len(barcode)):
        check_code = barcode + '?' * (n - (len(barcode) % n))
        check = list(barcode[:n])
        if '?' not in check:
            pattern = ''.join(f'[{c}?]' for c in check)
            if re.match(rf'^(?:{pattern})+$', check_code):
                # print(f'Found match. {barcode = } {check = }')
                return len(check)
            continue
        for i, c in enumerate(barcode[n:]):
            i %= n
            if c == check[i] or c == '?':
                continue
            if check[i] == '?':
                check[i] = c
                continue
            break
        else:
            # print(f'Found match. {barcode = } {check = }')
            return n
    return len(barcode)


def solve(barcodes: list[str]) -> int:
    return sum(map(check_barcode, barcodes))


if __name__ == '__main__':
    part1_args = []
    expected_1 = [(16, [TEST_INPUT])]  # [(<answer>, [<input>, *part1_args])]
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
