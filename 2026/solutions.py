from collections import Counter
from math import prod


def day_1(filename: str) -> tuple[int, int]:
    counts = [count for count, _ in Counter([int(data) for data in open(filename).read().splitlines()]).most_common()]

    part_1 = prod(counts[:3])
    part_2 = prod(counts[:-4:-1])

    return part_1, part_2


def day_2(filename: str) -> tuple[int, int]:
    program = open(filename).read().strip()

    colors = "roygbv"
    part_1 = sum((colors.index(b) - colors.index(a)) % len(colors) or len(colors) for a, b in zip("r" + program, program))

    colors = "rvbgyo"
    part_2 = len(colors) * len(program) - max(colors.index(character) for character in program)

    return part_1, part_2
