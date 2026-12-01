from collections import Counter
from math import prod


def day_1(filename: str) -> tuple[int, int]:
    counts = [count for count, _ in Counter([int(data) for data in open(filename).read().splitlines()]).most_common()]

    part_1 = prod(counts[:3])
    part_2 = prod(counts[:-4:-1])

    return part_1, part_2
