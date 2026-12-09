from collections.abc import Generator
import inspect
import sys
from pathlib import Path
from typing import NamedTuple, Self


def input_path() -> Path:
    caller_frame = inspect.stack()[1]
    file_path = Path(caller_frame.filename)
    if len(sys.argv) > 1:
        return Path(sys.argv[1])
    return file_path.parent / "inputs" / file_path.with_suffix(".txt").name


class Point(NamedTuple):
    x: int
    y: int

    def manhattan_distance(self, other: Point) -> int:
        return abs(other.x - self.x) + abs(other.y - self.y)

    def vector_distance(self, other: Point) -> Vector:
        return Vector(other.x - self.x, other.y - self.y)

    def translate(self, other: Vector) -> Self:
        return type(self)(self.x + other.dx, self.y + other.dy)

    def orthogonal_neighbors(self) -> Generator[Point]:
        yield Point(self.x - 1, self.y)
        yield Point(self.x + 1, self.y)
        yield Point(self.x, self.y - 1)
        yield Point(self.x, self.y + 1)


class Vector(NamedTuple):
    dx: int
    dy: int

    def __neg__(self) -> Vector:
        return Vector(-self.dx, -self.dy)

    def rotate_cw(self) -> Vector:
        return Vector(-self.dy, self.dx)

    def rotate_ccw(self) -> Vector:
        return Vector(self.dy, -self.dx)