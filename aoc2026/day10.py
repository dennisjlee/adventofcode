from collections import deque
from dataclasses import dataclass
from math import prod

from adventofcode.shared import Point, input_path


@dataclass
class Region:
    grid: list[str]

    def minimum_instructions(self) -> int:
        instruction_count = 0
        for x, char in enumerate(self.grid[1]):
            if char == "@":
                instruction_count += self.robot_bfs(Point(x, 1))
        return instruction_count

    def robot_bfs(self, p: Point) -> int:
        q = deque([(p, 0)])
        visited = set()
        while q:
            curr, move_count = q.popleft()
            visited.add(curr)
            for n in curr.orthogonal_neighbors():
                if n in visited:
                    continue
                match self.grid[n.y][n.x]:
                    case "S":
                        return move_count + 1
                    case ".":
                        q.append((n, move_count + 1))
        raise ValueError("Could not find shelter")


def main():
    with input_path().open() as f:
        raw_grids = f.read().split("\n\n")

    regions = [Region(raw_grid.strip().split("\n")) for raw_grid in raw_grids]
    print(prod(r.minimum_instructions() for r in regions))


if __name__ == "__main__":
    main()
