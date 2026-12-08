from collections import defaultdict, deque
from dataclasses import dataclass, field
from functools import partial
from itertools import combinations

from adventofcode.shared import Point as SharedPoint
from adventofcode.shared import Vector, input_path


def parse_int_tuple(raw: str) -> tuple[int, int]:
    s1, s2 = raw.split(",")
    return (int(s1), int(s2))


class Point(SharedPoint):

    def midpoint(self, other: Point) -> Point:
        return Point((self.x + other.x) // 2, (self.y + other.y) // 2)

@dataclass
class LocationGraph:
    nodes: set[str] = field(default_factory=set)
    
    locations: dict[str, Point] = field(default_factory=dict)

    relative_locations: dict[str, list[tuple[str, Vector]]] = field(default_factory=partial(defaultdict, list))

    midpoint: dict[str, list[tuple[str, str]]] = field(default_factory=partial(defaultdict, list))

    def parse_line(self, line: str) -> None:
        match line.strip().split():
            # X is at 123,456
            case [n1, _, _, raw_point]:
                self.locations[n1] = Point(*parse_int_tuple(raw_point))
                self.nodes.add(n1)

            # Y is -2,+8 from X
            case [n1, _, raw_vec, _, n2]:
                vec = Vector(*parse_int_tuple(raw_vec))
                self.relative_locations[n1].append((n2, vec))
                self.nodes.add(n1)
                self.nodes.add(n2)

            # Z is between X and Y
            case [n1, _, _, n2, _, n3]:
                self.midpoint[n1].append((n2, n3))
                self.nodes.add(n1)
                self.nodes.add(n2)
                self.nodes.add(n3)

    def find(self, node: str) -> Point:
        if loc := self.locations.get(node):
            return loc
        match self.midpoint.get(node):
            case list() as neighbors:
                for other1, other2 in neighbors:
                    loc1 = self.find(other1)
                    loc2 = self.find(other2)
                    return loc1.midpoint(loc2)
        if rel := self.relative_locations.get(node):
            other, vec = rel[0]
            return self.find(other).translate(vec)

        raise ValueError(f"node {node} not found")

    def explore(self):
        """Fill out locations for all nodes."""
        equivalent: dict[str, list[str]] = defaultdict(list)

        relative_locations = defaultdict(list)
        relative_map: dict[tuple[str, Vector], list[str]] = defaultdict(list)
        for n1, rel in self.relative_locations.items():
            for n2, vec in rel:
                relative_locations[n1].append((n2, vec))
                relative_locations[n2].append((n1, -vec))
                relative_map[(n1, vec)].append(n2)
                relative_map[(n2, -vec)].append(n1)

        for values in relative_map.values():
            if len(values) > 1:
                for v1, v2 in combinations(values, 2):
                    equivalent[v1].append(v2)
                    equivalent[v2].append(v1)

        # n1 -> [(n2, mid), ...] means that mid is at the midpoint of n1 and n2
        mirrors: dict[str, list[tuple[str, str]]] = defaultdict(list)

        midpoint_map: dict[tuple[str, str], list[str]] = defaultdict(list)
        for mid, neighbors in self.midpoint.items():
            neighbor_map: dict[str, list[str]] = defaultdict(list)
            for n1, n2 in neighbors:
                midpoint_map[(n1, n2)].append(mid)
                neighbor_map[n1].append(n2)
                neighbor_map[n2].append(n1)
                mirrors[n1].append((n2, mid))
                mirrors[n2].append((n1, mid))

            for values in neighbor_map.values():
                if len(values) > 1:
                    for v1, v2 in combinations(values, 2):
                        equivalent[v1].append(v2)
                        equivalent[v2].append(v1)
        for values in midpoint_map.values():
            if len(values) > 1:
                for v1, v2 in combinations(values, 2):
                    equivalent[v1].append(v2)
                    equivalent[v2].append(v1)

        print(f"Aliases: {len(equivalent)}")

        new_locations = dict(self.locations)
        while new_locations:
            new_locations = {}
            for n1, loc1 in list(self.locations.items()):
                if equiv := equivalent.get(n1):
                    for n2 in equiv:
                        if n2 not in self.locations:
                            self.locations[n2] = loc1

                if rel := relative_locations.get(n1):
                    for n2, vec in rel:
                        if n2 not in self.locations:
                            self.locations[n2] = loc1.translate(vec)
                            new_locations[n2] = self.locations[n2]

                if mirror_nodes := mirrors.get(n1):
                    for n2, mid in mirror_nodes:
                        match self.locations.get(n2), self.locations.get(mid):
                            case Point() as loc2, None:
                                self.locations[mid] = loc1.midpoint(loc2)
                                new_locations[mid] = self.locations[mid]
                            case None, Point() as loc_mid:
                                vec = loc_mid.vector_distance(loc1)
                                self.locations[n2] = loc_mid.translate(vec)
                                new_locations[n2] = self.locations[n2]
                            # case None, None:
                                # print(f"Not enough info for {mid} between {n1} and {n2}")
                
                # unnecessary?
                # if midpoint_nodes := midpoints.get(n1):
                #     for n2, n3 in midpoint_nodes:
                #         match self.locations.get(n2), self.locations.get(n3):
                #             case Point() as loc2, None:
                #                 vec = loc2.vector_distance(loc1)
                #                 self.locations[n3] = loc1.translate(vec)
                #                 new_locations[n3] = self.locations[n3]
                #             case None, Point() as loc3:
                #                 vec = loc3.vector_distance(loc1)
                #                 self.locations[n2] = loc1.translate(vec)
                #                 new_locations[n2] = self.locations[n2]


            print(f"Processed {len(new_locations)} new locations")

        print(len(self.locations), len(self.nodes))
        print("X:", self.locations.get("X"))


def main():
    g = LocationGraph()

    with input_path().open() as f:
        for line in f:
            g.parse_line(line)

    # g.finalize()

    print(g.find("SHOVEL"))
    g.explore()


if __name__ == "__main__":
    main()
