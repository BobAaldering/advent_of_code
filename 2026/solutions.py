import re
from collections import Counter
from itertools import combinations, permutations, product
from math import prod, inf, isqrt
from typing import Any
import networkx as nx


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


def day_5(filename: str) -> tuple[int, int]:
    buttons = re.findall(r"\[(.*?)]", open(filename).read())

    def _press(n: int, b: str) -> int:
        if b.isdigit():
            return int(str(n) + b) if n else int(b)

        if b.startswith("*"):
            return n * int(b[1:])

        if b.startswith("/"):
            return n // int(b[1:])

        if "->" in b:
            a, c = b.split("->")
            return int(str(n).replace(a, c))

        if b == "oct":
            return int(oct(n)[2:])

        return n // 10  # Operation 'bksp'

    def _reach(parsed_buttons: list[str], steps: int | float = inf, limit: int | float = inf) -> set[int]:
        possible = {0}
        current = {0}

        # Use a 'BFS':
        while current and steps > 0:
            new = set()

            for n in current:
                for b in parsed_buttons:
                    result = _press(n, b)
                    if result > limit:
                        result = n

                    if result not in possible:
                        new.add(result)

            possible |= new
            current = new
            steps -= 1

        return possible

    part_1 = sum(_reach(buttons, steps=3))
    part_2 = sum(_reach(buttons, limit=9999))

    return part_1, part_2


def day_6(filename: str) -> tuple[int, tuple[int, tuple[int, int]]]:
    graph = nx.Graph(
        (node, neighbor)
        for line in open(filename)
        for node, neighbors in [line.strip().split("-")]
        for neighbor in neighbors.split(",")
    )

    def _pos(n: str) -> tuple[int, int]:
        da, db, de = (distances[x][n] for x in (a, b, e))

        return (
            (da + de - side) // 2,
            (da + db - side) // 2,
        )

    def _orient(p: tuple[int, int]) -> tuple[Any, ...]:
        anchors = {
            "1": (47, 30),
            "2": (29, 59),
            "3": (56, 35)
        }

        for axes in permutations((0, 1)):
            for signs in product((-1, 1), repeat=2):
                transform = lambda pos: tuple(signs[i] * pos[axes[i]] for i in range(2))

                offset = tuple(
                    x - y
                    for x, y in zip(anchors["1"], transform(_pos("1")))
                )

                if all(
                    tuple(x + y for x, y in zip(transform(_pos(n)), offset)) == xy
                    for n, xy in anchors.items()
                ):
                    return tuple(
                        x + y for x, y in zip(transform(p), offset)
                    )

        raise ValueError("Could not determine grid orientation!")

    corners = [n for n, degree in graph.degree if degree == 2]

    distances = {
        n: nx.single_source_shortest_path_length(graph, n)
        for n in corners
    }

    a, c = max(combinations(corners, 2), key=lambda pair: distances[pair[0]][pair[1]])
    b, e = (n for n in corners if n not in (a, c))

    side = distances[a][b]

    part_1 = next(n for n in graph if _pos(n) == (side // 2, side // 2))
    part_2 = _orient(_pos("2026"))

    return part_1, part_2


def day_8(filename: str) -> tuple[str, str]:
    data = dict(line.strip().split(": ") for line in open(filename))

    def _generate_password(seed: str, password_start: int, password_length: int) -> str:
        def _get_char(i: int) -> str:
            while i >= len(seed):
                x = i - len(seed)
                step = (isqrt(8 * x + 1) + 1) // 2
                offset = x - step * (step - 1) // 2
                i = 2 * step - 2 - offset

            return seed[i]

        return "".join(_get_char(i) for i in range(password_start - 1, password_start + password_length - 1))

    part_1 = _generate_password(data["Seed"], int(data["Password start"]), int(data["Password length"]))
    part_2 = _generate_password(data["Seed"], int(data["Password start"]) + 100000000000000, int(data["Password length"]))

    return part_1, part_2


def day_11(filename: str) -> tuple[int, int]:
    def _parse_instructions(lines):
        return [
            (
                parts[1],
                int(parts[2] if parts[0] == "acc" else parts[0]),
                tuple(condition[0].replace("acc ", "").split()) if condition else None
            )
            for line in lines
            for instruction, *condition in [line.split(" if ")]
            for parts in [instruction.split(" = ")[1].split()]
        ]

    def _calculate_product_location(logistic_instructions, accumulator):
        for operation, value, condition in logistic_instructions:
            if condition:
                operator, threshold = condition

                if not eval(f"{accumulator} {operator} {threshold}"):
                    continue

            accumulator = accumulator + value if operation == "+" else value - accumulator

        return accumulator

    with open(filename) as file:
        instructions = _parse_instructions(file.read().splitlines())

    part_1 = _calculate_product_location(instructions, 2026)
    part_2 = 0

    return part_1, part_2
