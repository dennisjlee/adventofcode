import sys
from collections import Counter
from operator import itemgetter
from pathlib import Path

SEQUENCE = list("roygbv")
LEN = len(SEQUENCE)


def main():
    with Path(sys.argv[1]).open() as f:
        program = f.read().strip()

    distance1 = 0
    for waypoint in program:
        distance1 += compute_distance_moved(waypoint, distance1 % LEN)
    print(distance1)

    program_waypoints = Counter(program)
    distance2 = 0
    while program_waypoints:
        i = distance2 % LEN
        data = [
            (compute_distance_moved(waypoint, i), waypoint, count)
            for waypoint, count in program_waypoints.items()
        ]
        (delta, waypoint, count) = max(data, key=itemgetter(0))
        distance2 += delta + LEN * (count - 1)
        del program_waypoints[waypoint]
    print(distance2)


def compute_distance_moved(waypoint: str, i: int) -> int:
    try:
        next_i = SEQUENCE.index(waypoint, i + 1)
        return next_i - i
    except ValueError:
        next_i = SEQUENCE.index(waypoint)
        return LEN + next_i - i

if __name__ == "__main__":
    main()
