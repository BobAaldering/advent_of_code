from collections import Counter
from itertools import combinations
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


def day_3(filename: str) -> tuple[int, int]:
    grid = open(filename).read().splitlines()
    trees = {(x, y) for y, row in enumerate(grid) for x, cell in enumerate(row) if cell == "#"}

    part_1 = sum(
        (x + side, y) in trees
        and (x, y + side) in trees
        and (x + side, y + side) in trees
        for x, y in trees
        for side in range(1, min(len(grid[0]) - x, len(grid) - y))
    )

    part_2 = sum(
        all(point in trees for point in ((x - dy, y + dx), (u - dy, v + dx))) + all(point in trees for point in ((x + dy, y - dx), (u + dy, v - dx)))
        for (x, y), (u, v) in combinations(trees, 2)
        for dx, dy in [(u - x, v - y)]
    ) // 4

    return part_1, part_2


def day_4(filename: str) -> tuple[int, int]:
    barcodes = open(filename).read().splitlines()

    def _minimum_instructions(barcode: str) -> int:
        for size in range(1, len(barcode) + 1):
            colors = {}

            if all(color == "?" or colors.setdefault(index % size, color) == color for index, color in enumerate(barcode)):
                return size

        return len(barcode)

    part_1 = sum(_minimum_instructions(barcode) for barcode in barcodes)
    part_2 = _minimum_instructions("".join(barcodes))

    return part_1, part_2
