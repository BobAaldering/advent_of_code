from collections import Counter
from math import prod


def day_1(filename: str) -> tuple[int, int]:
    counts = Counter([int(data) for data in open(filename).read().splitlines()])

    part_1 = prod(n for n, _ in counts.most_common(3))
    part_2 = prod(n for n, _ in counts.most_common()[:-4:-1])

    return part_1, part_2
