import re
from collections import Counter
from dataclasses import dataclass
from itertools import combinations, islice, permutations, product
from math import prod, inf, isqrt
from typing import Any, Generator
import networkx as nx
from sympy import Symbol, linsolve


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


def day_7(filename: str) -> tuple[tuple[int, int], tuple[int, int]]:
    rules = []
    names = set()

    with open(filename) as file:
        for line in file:
            name, instruction = line.strip().split(" is ")
            if instruction.startswith("at "):
                value = tuple(map(int, instruction[3:].split(",")))
                kind, dependencies = "absolute", ()

            elif " from " in instruction:
                offset, dependency = instruction.split(" from ")
                value = tuple(map(int, offset.split(",")))
                kind, dependencies = "relative", (dependency,)

            else:
                first, second = instruction.removeprefix("between ").split(" and ")
                value = None
                kind, dependencies = "between", (first, second)

            rules.append((name, kind, dependencies, value))
            names.update((name, *dependencies))

    coordinates = {name: (Symbol(f"{name}_x"), Symbol(f"{name}_y")) for name in names}
    graph = nx.Graph()
    graph.add_nodes_from(names)

    for name, _, dependencies, _ in rules:
        graph.add_edges_from((name, dependency) for dependency in dependencies)

    def _rule_equations(name: str, kind: str, dependencies: tuple, value: tuple | None) -> tuple:
        x, y = coordinates[name]

        if kind == "absolute":
            assert value is not None
            return x - value[0], y - value[1]

        if kind == "relative":
            assert value is not None
            sx, sy = coordinates[dependencies[0]]
            dx, dy = value

            return x - sx - dx, y - sy - dy

        (x1, y1), (x2, y2) = (coordinates[dependency] for dependency in dependencies)

        return 2 * x - x1 - x2, 2 * y - y1 - y2

    def _solve(target: str) -> tuple[int, int]:
        component = nx.node_connected_component(graph, target)
        variables = [coordinate for name in component for coordinate in coordinates[name]]
        component_equations = [
            equation
            for name, kind, dependencies, value in rules
            if name in component
            for equation in _rule_equations(name, kind, dependencies, value)
        ]

        solution = next(iter(linsolve(component_equations, variables)))
        x, y = (solution[variables.index(coordinate)] for coordinate in coordinates[target])

        return int(x), int(y)

    part_1 = _solve("SHOVEL")
    part_2 = _solve("X")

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


def day_9(filename: str) -> tuple[int, int]:
    with open(filename) as file:
        grid = file.read().splitlines()

    directions = {
        "|": ((-1, 0), (1, 0)),
        "-": ((0, -1), (0, 1)),
        "F": ((1, 0), (0, 1)),
        "7": ((1, 0), (0, -1)),
        "L": ((-1, 0), (0, 1)),
        "J": ((-1, 0), (0, -1)),
    }
    costs = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
    shapes = {frozenset(offsets): shape for shape, offsets in directions.items()}
    board = {
        (row, column): {
            (row + dr, column + dc) for dr, dc in directions.get(tile, ((-1, 0), (1, 0), (0, -1), (0, 1)))
        }
        for row, line in enumerate(grid)
        for column, tile in enumerate(line)
        if tile != "#"
    }

    def _deduce(remove_loops: bool) -> int:
        connections = {position: neighbors.copy() for position, neighbors in board.items()}

        while True:
            previous = {position: neighbors.copy() for position, neighbors in connections.items()}

            for position, neighbors in connections.items():
                if len(neighbors) == 2:
                    continue

                connections[position] = {
                    neighbor
                    for neighbor in neighbors
                    if neighbor in connections and position in connections[neighbor]
                }
                neighbors = connections[position]
                fixed = {neighbor for neighbor in neighbors if len(connections[neighbor]) == 2}

                if len(fixed) == 2:
                    connections[position] = fixed

                elif remove_loops and len(fixed) == 1:
                    previous_position, endpoint = position, next(iter(fixed))

                    while len(connections[endpoint]) == 2:
                        previous_position, endpoint = endpoint, next(iter(connections[endpoint] - {previous_position}))

                    connections[position].discard(endpoint)

            if connections == previous:
                break

        return sum(
            costs[shape] * (1 + row + 1000 * column)
            for (row, column), neighbors in connections.items()
            if (shape := shapes.get(frozenset((r - row, c - column) for r, c in neighbors))) is not None
        )

    part_1 = _deduce(remove_loops=False)
    part_2 = _deduce(remove_loops=True)

    return part_1, part_2


def day_11(filename: str) -> tuple[int, int]:
    def _parse_instructions(lines: list[str]) -> list[tuple]:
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

    def _calculate_product_location(logistic_instructions: list[tuple], accumulator: int) -> int:
        for operation, value, condition in logistic_instructions:
            if condition:
                operator, threshold = condition

                if not eval(f"{accumulator} {operator} {threshold}"):
                    continue

            accumulator = accumulator + value if operation == "+" else value - accumulator

        return accumulator

    def _merge_ranges(ranges: Generator) -> list:
        ranges = sorted(ranges)
        merged = []

        for low, high in ranges:
            if merged and low <= merged[-1][1] + 1:
                merged[-1] = (merged[-1][0], max(merged[-1][1], high))

            else:
                merged.append((low, high))

        return merged

    def _reverse_instruction(ranges: list, instruction: tuple) -> list:
        operation, value, condition = instruction

        inverse = lambda low, high: (low - value, high - value) if operation == "+" else (value - high, value - low)

        if condition is None:
            return [inverse(low, high) for low, high in ranges]

        operator, threshold = condition
        threshold = int(threshold)
        applied_domain, skipped_domain = ((-inf, threshold - 1), (threshold, inf)) if operator == "<" else ((threshold + 1, inf), (-inf, threshold))

        possible = []

        sources = (ranges, [inverse(low, high) for low, high in ranges])
        for source, domain in zip(sources, (skipped_domain, applied_domain)):
            possible.extend((max(low, domain[0]), min(high, domain[1])) for low, high in source)

        return _merge_ranges((low, high) for low, high in possible if low <= high)

    with open(filename) as file:
        instructions = _parse_instructions(file.read().splitlines())

    part_1 = _calculate_product_location(instructions, 2026)

    possible_locations = [(2026, 2026)]

    for instruction in reversed(instructions):
        possible_locations = _reverse_instruction(possible_locations, instruction)

    part_2 = sum(high - low + 1 for low, high in possible_locations)

    return part_1, part_2


def day_12(filename: str) -> tuple[int, None]:
    @dataclass(frozen=True)
    class Room:
        recursive: tuple[str, ...]
        mundane: tuple[str, ...]

    def _parse_rooms(text: str) -> dict[str, Room]:
        lines = iter(line.strip() for line in text.splitlines() if line.strip())
        read_rooms = {}

        for header in lines:
            name = re.fullmatch(r'Room\s+"(.+)":', header).group(1)
            first_row = next(lines)
            recursive = (first_row, *islice(lines, len(first_row) - 1))
            mundane = tuple(islice(lines, len(first_row)))
            read_rooms[name] = Room(recursive, mundane)

        return read_rooms

    with open(filename) as file:
        rooms = _parse_rooms(file.read())

    directions = ((-1, 0), (0, 1), (1, 0), (0, -1))

    def _doors(grid: tuple[str, ...]) -> dict:
        edges = (
            ((0, k) for k in range(len(grid))),
            ((k, len(grid) - 1) for k in range(len(grid))),
            ((len(grid) - 1, k) for k in range(len(grid))),
            ((k, 0) for k in range(len(grid))),
        )

        return {
            (side, offset): position
            for side, positions in enumerate(edges)
            for offset, position in enumerate(positions)
            if grid[position[0]][position[1]] == "."
        }

    def _summarize(graph: nx.Graph, room_doors: dict) -> dict:
        return {
            (start, end): distances[target]
            for start, source in room_doors.items()
            for distances in [nx.single_source_dijkstra_path_length(graph, source, weight="weight")]
            for end, target in room_doors.items()
            if start < end and target in distances
        }

    def _mundane_paths(grid: tuple[str, ...]) -> dict:
        graph = nx.grid_2d_graph(len(grid), len(grid))

        graph.remove_nodes_from(
            (r, c)
            for r in range(len(grid))
            for c in range(len(grid))
            if grid[r][c] == "#"
        )
        nx.set_edge_attributes(graph, {edge: 1 for edge in graph.edges}, "weight")

        return _summarize(graph, _doors(grid))

    summaries = {name: _mundane_paths(room.mundane) for name, room in rooms.items()}  # Summaries retain only door-to-door distances, so expanded maps stay compact.
    tile_width = len(rooms["T"].mundane)

    def _expand(template: tuple[str, ...], room_summaries: dict) -> dict:
        graph = nx.Graph()

        for row, values in enumerate(template):
            for column, room in enumerate(values):
                for (a, b), distance in room_summaries[room].items():
                    graph.add_edge((row, column, *a), (row, column, *b), weight=distance)

        boundary = {}

        for node in tuple(graph.nodes):
            row, column, side, offset = node

            if (row == 0, column == len(template) - 1, row == len(template) - 1, column == 0)[side]:
                position = (column if side in (0, 2) else row) * tile_width + offset
                boundary[node] = (side, position)

            if side in (1, 2):
                dr, dc = directions[side]
                neighbor = (row + dr, column + dc, (side + 2) % 4, offset)

                if neighbor in graph:
                    graph.add_edge(node, neighbor, weight=1)

        return _summarize(graph, {label: node for node, label in boundary.items()})

    for _ in range(9):
        summaries = {name: _expand(room.recursive, summaries) for name, room in rooms.items()}
        tile_width *= len(rooms["T"].recursive)

    part_1 = int(min(distance for (start, end), distance in summaries["T"].items() if {start[0], end[0]} == {1, 3}))

    return part_1, None
