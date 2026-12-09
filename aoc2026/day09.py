from collections import defaultdict
from dataclasses import dataclass, field
from functools import cached_property, partial

from adventofcode.shared import Point, input_path

BASE_TIMES = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}


@dataclass
class Mainboard:
    grid: list[list[str]]
    possible: dict[Point, set[Point]] = field(default_factory=partial(defaultdict, set))
    definite: dict[Point, set[Point]] = field(default_factory=partial(defaultdict, set))

    def add_possible(self, p1: Point, p2: Point):
        self.possible[p1].add(p2)
        self.possible[p2].add(p1)

    def set_definite(self, p: Point, neighbors: set[Point]):
        self.definite[p] = neighbors
        self.possible[p] = neighbors
        for other_neighbor in p.orthogonal_neighbors():
            if other_neighbor in neighbors:
                self.definite[other_neighbor].add(p)
            else:
                self.possible[other_neighbor].discard(p)

    def required_print_time(self):
        total = 0
        for y, row in enumerate(self.grid):
            for x, cell in enumerate(row):
                position_factor = 1 + x * 1000 + y
                if base_time := BASE_TIMES.get(cell):
                    total += base_time * position_factor
        return total

    @cached_property
    def width(self):
        return len(self.grid[0])

    @cached_property
    def height(self):
        return len(self.grid)

    def __str__(self) -> str:
        return "\n".join("".join(row) for row in self.grid)

    def deduce_missing(self):
        for y, row in enumerate(self.grid):
            for x, cell in enumerate(row):
                p = Point(x, y)
                if cell == ".":
                    if y > 0:
                        self.add_possible(p, Point(x, y - 1))
                    if y < self.height - 1:
                        self.add_possible(p, Point(x, y + 1))
                    if x > 0:
                        self.add_possible(p, Point(x - 1, y))
                    if x < self.width - 1:
                        self.add_possible(p, Point(x + 1, y))

        for y, row in enumerate(self.grid):
            for x, cell in enumerate(row):
                p = Point(x, y)
                match cell:
                    case "-":
                        self.set_definite(p, {Point(x - 1, y), Point(x + 1, y)})
                    case "|":
                        self.set_definite(p, {Point(x, y - 1), Point(x, y + 1)})
                    case "F":
                        self.set_definite(p, {Point(x + 1, y), Point(x, y + 1)})
                    case "L":
                        self.set_definite(p, {Point(x, y - 1), Point(x + 1, y)})
                    case "7":
                        self.set_definite(p, {Point(x - 1, y), Point(x, y + 1)})
                    case "J":
                        self.set_definite(p, {Point(x, y - 1), Point(x - 1, y)})
                    case "#":
                        self.set_definite(p, set())

        while True:
            new_connections = 0
            for y, row in enumerate(self.grid):
                for x, cell in enumerate(row):
                    if cell == ".":
                        p = Point(x, y)
                        possible = self.possible[p]
                        if len(possible) == 2:
                            self.set_definite(p, possible)
                            self.grid[y][x] = compute_letter(p, possible)
                            new_connections += 1
                        definite = self.definite[p]
                        if len(definite) == 2:
                            self.set_definite(p, definite)
                            self.grid[y][x] = compute_letter(p, definite)
                            new_connections += 1

            if new_connections == 0:
                break


def compute_letter(p: Point, connections: set[Point]) -> str:
    north = Point(p.x, p.y - 1)
    east = Point(p.x + 1, p.y)
    south = Point(p.x, p.y + 1)
    west = Point(p.x - 1, p.y)
    if north in connections:
        if south in connections:
            return "|"
        elif east in connections:
            return "L"
        elif west in connections:
            return "J"
    elif south in connections:
        if east in connections:
            return "F"
        elif west in connections:
            return "7"
    return "-"


def main():
    with input_path().open() as f:
        grid = [list(line.strip()) for line in f.readlines()]

    grid_sample = [
        list(line.strip())
        for line in """
            ...#..
            ......
            F...F.
            L..7..
            ......
            ...#..
        """.strip().split("\n")
    ]

    board = Mainboard(grid)
    board.deduce_missing()
    print(board.required_print_time())


if __name__ == "__main__":
    main()
