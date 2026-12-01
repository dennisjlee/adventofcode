from collections import Counter
from math import prod
from pathlib import Path
import sys


def main():

    container_ids: Counter[int] = Counter()
    with Path(sys.argv[1]).open() as f:
        for line in f.readlines():
            container_ids[int(line.strip())] += 1

    top_three = container_ids.most_common(3)
    print(prod(x for x, _ in top_three))

    bottom_three = sorted(container_ids.items(), key=lambda x: x[1])[:3]
    print(prod(x for x, _ in bottom_three))


if __name__ == "__main__":
    main()
