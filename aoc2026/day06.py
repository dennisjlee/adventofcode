import operator
import sys
from collections import defaultdict, deque
from collections.abc import Generator
from dataclasses import dataclass, field
from functools import reduce
from pathlib import Path
from typing import NamedTuple


def input_path() -> Path:
    file_path = Path(__file__)
    if len(sys.argv) > 1:
        return Path(sys.argv[1])
    return file_path.parent / "inputs" / file_path.with_suffix(".txt").name


class Point(NamedTuple):
    x: int
    y: int

    def manhattan_distance(self, other: Point) -> int:
        return abs(self.x - other.x) + abs(self.y - other.y)

    def neighbors(self) -> Generator[Point]:
        for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0)):
            yield Point(self.x + dx, self.y + dy)


@dataclass
class LightGraph:
    edges: dict[int, set[int]] = field(default_factory=lambda: defaultdict(set))

    def parse_line(self, line: str) -> None:
        p1, p2 = line.strip().split("-", 2)
        src = int(p1)
        for target in p2.split(","):
            self.add_edge(src, int(target))

    def add_edge(self, src: int, target: int):
        self.edges[src].add(target)
        self.edges[target].add(src)

    def find_middle(self) -> int:
        corners = [
            src for src, destinations in self.edges.items() if len(destinations) == 2
        ]
        distances_by_corner = {corner: self.distances(corner) for corner in corners}
        return next(
            n
            for n in self.edges
            if len({distances_by_corner[c][n] for c in corners}) == 1
        )

    def distances(self, src: int) -> dict[int, int]:
        distances = {src: 0}
        q = deque([src])
        while q:
            n = q.popleft()
            n_dist = distances[n]
            for dest in self.edges[n]:
                if dest not in distances:
                    distances[dest] = n_dist + 1
                    q.append(dest)

        return distances

    def shortest_path(self, src: int, target: int) -> list[int]:
        paths = {src: [src]}
        q = deque([src])
        while q:
            n = q.popleft()
            path = paths[n]
            for dest in self.edges[n]:
                if dest not in paths:
                    new_path = path + [dest]
                    if dest == target:
                        return new_path
                    paths[dest] = new_path
                    q.append(dest)

        raise ValueError("No path found")

    def filter_coords(
        self, initial_coordinates_by_node: dict[int, Point], src: int, target: int
    ) -> set[Point]:
        assert set(initial_coordinates_by_node.keys()) == {1, 2, 3}
        assert src in initial_coordinates_by_node
        triangulation_distances = {
            n: self.distances(n) for n in initial_coordinates_by_node
        }

        coordinates_by_node = {
            n: {coord} for n, coord in initial_coordinates_by_node.items()
        }
        locked_coordinates = set(initial_coordinates_by_node.values())

        path = self.shortest_path(src, target)
        for i, curr in enumerate(path[1:], start=1):
            predecessor_coords = coordinates_by_node[path[i - 1]]
            possible_coordinates: set[Point] = set()
            for coord in predecessor_coords:
                possible_coordinates.update(coord.neighbors())
            possible_coordinates -= locked_coordinates
            graph_distances = tuple(
                triangulation_distances[s][curr]
                for s in initial_coordinates_by_node
            )

            distances_by_coord = {
                p: tuple(
                    p.manhattan_distance(p_init)
                    for p_init in initial_coordinates_by_node.values()
                )
                for p in possible_coordinates
            }
            filtered_coords = {p for p, distances in distances_by_coord.items() if distances == graph_distances}

            if len(filtered_coords) == 1:
                locked_coordinates.add(next(iter(filtered_coords)))
            coordinates_by_node[curr] = filtered_coords

        return coordinates_by_node[target]


def main():
    g = LightGraph()
    with input_path().open() as f:
        for line in f:
            g.parse_line(line)

    print(g.find_middle())

    initial_coordinates = {
        1: Point(47, 30),
        2: Point(29, 59),
        3: Point(56, 35),
    }

    candidates = [
        g.filter_coords(initial_coordinates, src, 2026)
        for src in (1, 2, 3)
    ]
    print(reduce(operator.and_, candidates))


if __name__ == "__main__":
    main()
