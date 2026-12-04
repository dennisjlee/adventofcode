import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path
from typing import NamedTuple


class Point(NamedTuple):
    x: int
    y: int

    def manhattan_distance(self, other: Point) -> int:
        return abs(other.x - self.x) + abs(other.y - self.y)

    def vector_distance(self, other: Point) -> Vector:
        return Vector(other.x - self.x, other.y - self.y)

    def translate(self, other: Vector) -> Point:
        return Point(self.x + other.dx, self.y + other.dy)


class Vector(NamedTuple):
    dx: int
    dy: int

    def __neg__(self) -> Vector:
        return Vector(-self.dx, -self.dy)

    def rotate_cw(self) -> Vector:
        return Vector(-self.dy, self.dx)

    def rotate_ccw(self) -> Vector:
        return Vector(self.dy, -self.dx)


def main():
    with Path(sys.argv[1]).open() as f:
        grid = f.read().splitlines()

    trees: set[Point] = set()
    trees_by_coord: dict[int, dict[int, Point]] = defaultdict(dict)

    for y, row in enumerate(grid):
        for x, char in enumerate(row):
            if char == "#":
                point = Point(x, y)
                trees.add(point)
                trees_by_coord[y][x] = point

    # part 1
    square_count1 = 0
    for y1, row_trees in trees_by_coord.items():
        # should iterate in ascending Y order
        for t1, t2 in combinations(row_trees.values(), 2):
            distance = t1.manhattan_distance(t2)
            y2 = y1 + distance
            if (
                y2 in trees_by_coord
                and trees_by_coord[y2].get(t1.x)
                and trees_by_coord[y2].get(t2.x)
            ):
                square_count1 += 1

    print(square_count1)

    # part 2
    square_count2 = 0

    for y1, row1_trees in trees_by_coord.items():
        for y2, row2_trees in trees_by_coord.items():
            if y2 <= y1:
                continue
            for t1 in row1_trees.values():
                for t2 in row2_trees.values():
                    if t2.x < t1.x:
                        continue
                    v = t1.vector_distance(t2)
                    t3 = t2.translate(v.rotate_cw())
                    if t3 in trees:
                        t4 = t3.translate(-v)
                        if t4 in trees:
                            square_count2 += 1

    print(square_count2)


if __name__ == "__main__":
    main()
