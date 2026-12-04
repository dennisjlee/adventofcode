import sys
from collections import Counter
from pathlib import Path
from typing import NamedTuple


class DistanceAnswer(NamedTuple):
    distance_moved: int
    next_index: int


SEQUENCE = list("roygbv")


def main():
    with Path(sys.argv[1]).open() as f:
        program = f.read().strip()

    i = 0
    distance1 = 0
    for waypoint in program:
        delta, i = compute_distance(waypoint, i)
        distance1 += delta
    print(distance1)

    program_waypoints = Counter(program)
    i = 0
    distance2 = 0
    while program_waypoints:
        data = [
            (compute_distance(waypoint, i), waypoint, count)
            for waypoint, count in program_waypoints.items()
        ]
        ((delta, i), waypoint, count) = max(
            data, key=lambda item: item[0].distance_moved
        )
        distance2 += delta + 6 * (count - 1)
        del program_waypoints[waypoint]
    print(distance2)


def compute_distance(waypoint: str, i: int) -> DistanceAnswer:
    try:
        next_i = SEQUENCE.index(waypoint, i + 1)
        distance_moved = next_i - i
    except ValueError:
        distance_moved = 6 - i
        next_i = SEQUENCE.index(waypoint)
        distance_moved += next_i
    return DistanceAnswer(distance_moved, next_i)


if __name__ == "__main__":
    main()
