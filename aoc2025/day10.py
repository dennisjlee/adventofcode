from __future__ import annotations

import heapq
import re
import sys
from functools import reduce
from itertools import combinations
from operator import xor
from pathlib import Path
from typing import Any, Iterable, NamedTuple

import numpy as np

MACHINE_RE = re.compile(r"\[(.+)] (.*) \{(.+)\}")
TOGGLES_RE = re.compile(r"\(([\d,]+)\)")


def bit_mask(indices: Iterable[int]):
    mask = 0
    for index in indices:
        mask |= 1 << index
    return mask


def parse_ints(string: str) -> list[int]:
    return [int(s) for s in string.split(",")]


def extended_gcd(a: int, b: int) -> tuple[int, int, int]:
    """Returns (g, s, t) such that s*a + t*b = g = gcd(|a|, |b|), with g >= 0."""
    if b == 0:
        return (a, 1, 0) if a >= 0 else (-a, -1, 0)
    if b < 0:
        # gcd(a, b) = gcd(a, -b); negate t to compensate
        g, s, t = extended_gcd(a, -b)
        return g, s, -t
    g, s, t = extended_gcd(b, a % b)
    return g, t, s - (a // b) * t


def column_hnf(
    A: list[list[int]], b: list[int]
) -> tuple[list[int], list[list[int]]]:
    """Solve A*x = b for integers using the column Hermite Normal Form.

    Finds a unimodular matrix V such that A*V = H, where H has a lower-triangular
    non-zero block on the left and all-zero columns on the right.

    Substituting x = V*y turns the system into H*y = b, which is solved by
    forward substitution. The free variables in y (those matching zero columns of H)
    give the null space of A.

    Returns:
        x_particular: integer particular solution (free variables set to 0)
        null_vectors:  list of integer null space basis vectors
    """
    n_bits = len(A)
    n_toggles = len(A[0])

    # Stack A on top of an n_toggles×n_toggles identity to form M of shape
    # (n_bits + n_toggles) × n_toggles.  Column operations applied to M update
    # both blocks: the top becomes H, the bottom accumulates into V.
    M = [row[:] for row in A] + [
        [1 if i == j else 0 for j in range(n_toggles)]
        for i in range(n_toggles)
    ]

    pivot_rows: list[int] = []  # pivot_rows[i] = the row where column i's pivot lives

    for row in range(n_bits):
        # After assigning k pivots, columns 0..k-1 are fixed; columns k..n-1 are active.
        start = len(pivot_rows)
        nonzero = [c for c in range(start, n_toggles) if M[row][c] != 0]

        if not nonzero:
            continue  # this row is linearly dependent — skip it

        # Use the extended GCD to collapse all nonzero active entries in this row
        # down to a single entry (the GCD of all of them).
        while len(nonzero) > 1:
            c1, c2 = nonzero[0], nonzero[1]
            a_val, b_val = M[row][c1], M[row][c2]
            g, s, t = extended_gcd(a_val, b_val)

            # Apply the 2×2 Bezout column transformation to columns c1 and c2.
            # After this:  entry at (row, c1) = g,  entry at (row, c2) = 0.
            # det of the 2×2 = s*(a_val//g) + t*(b_val//g) = (s*a+t*b)/g = 1, so unimodular.
            for r in range(n_bits + n_toggles):
                old1, old2 = M[r][c1], M[r][c2]
                M[r][c1] = s * old1 + t * old2
                M[r][c2] = -(b_val // g) * old1 + (a_val // g) * old2

            nonzero = [c for c in nonzero if M[row][c] != 0]

        pivot_col = nonzero[0]

        # Canonical form requires a positive pivot
        if M[row][pivot_col] < 0:
            for r in range(n_bits + n_toggles):
                M[r][pivot_col] = -M[r][pivot_col]

        # Swap the pivot column into its canonical position (column index = start)
        if pivot_col != start:
            for r in range(n_bits + n_toggles):
                M[r][pivot_col], M[r][start] = M[r][start], M[r][pivot_col]

        pivot_rows.append(row)

    rank = len(pivot_rows)
    # Top block is now H; bottom block is V.
    H = [M[r][:] for r in range(n_bits)]
    V = [M[n_bits + r][:] for r in range(n_toggles)]

    # Forward substitution to solve H*y = b.
    # For pivot column i (pivot at row pivot_rows[i]):
    #   H[pivot_rows[i]][i] * y[i]  =  b[pivot_rows[i]]  -  sum_{j<i} H[pivot_rows[i]][j]*y[j]
    # The free variables y[rank..n_toggles-1] stay at 0 for the particular solution.
    y = [0] * n_toggles
    for i in range(rank):
        pr = pivot_rows[i]
        rhs = b[pr] - sum(H[pr][j] * y[j] for j in range(i))
        assert rhs % H[pr][i] == 0, f"no integer solution: {rhs} % {H[pr][i]} != 0"
        y[i] = rhs // H[pr][i]

    # x_particular = V * y  (V stored row-by-row)
    x_particular = [sum(V[i][j] * y[j] for j in range(n_toggles)) for i in range(n_toggles)]

    # Null vectors are the columns of V that correspond to zero columns of H (indices rank..n-1).
    # Since V is stored row-by-row, column k of V = [V[i][k] for all i].
    null_vectors = [
        [V[i][k] for i in range(n_toggles)]
        for k in range(rank, n_toggles)
    ]

    return x_particular, null_vectors


class SearchState(NamedTuple):
    move_count: int
    joltages: list[int]  # decrement until we get to zero
    possible_toggles: list[list[int]]

    def __lt__(self, other: Any) -> bool:
        if not isinstance(other, SearchState):
            return False
        if self.move_count != other[0]:
            return self.move_count < other[0]
        sum_self = sum(self.joltages)
        sum_other = sum(other.joltages)
        if sum_self != sum_other:
            return sum_self < sum_other
        return len(self.possible_toggles) < len(other.possible_toggles)

    def solved(self) -> bool:
        return all(j == 0 for j in self.joltages)

    def updated_joltages(self, toggle: list[int], count: int) -> list[int]:
        new_joltages = self.joltages.copy()
        for i in toggle:
            new_joltages[i] -= count
        return new_joltages

    def successors(self) -> Iterable[SearchState]:
        if len(self.possible_toggles) == 0:
            return
        first_toggle = self.possible_toggles[0]
        max_press_count = min(self.joltages[i] for i in first_toggle)

        # Special case for the last toggle - immediately press it the max number of times
        if len(self.possible_toggles) == 1:
            yield SearchState(
                self.move_count + max_press_count,
                self.updated_joltages(first_toggle, max_press_count),
                [],
            )
            return

        # Skip the first toggle entirely
        yield SearchState(self.move_count, self.joltages, self.possible_toggles[1:])

        # Try every possible count of the first toggle
        for count in range(1, max_press_count + 1):
            yield SearchState(
                self.move_count + count,
                self.updated_joltages(first_toggle, count),
                self.possible_toggles[1:],
            )


class Machine(NamedTuple):
    target: int  # little-endian bit-string
    toggle_masks: list[int]  # bit-masks
    toggle_indices: list[list[int]]
    joltages: list[int]

    @staticmethod
    def parse(line: str) -> Machine:
        match = MACHINE_RE.match(line)
        assert match
        target_str, toggles_str, joltages_str = match.groups()

        num_bits = len(target_str)
        target = bit_mask(i for i in range(num_bits) if target_str[i] == "#")

        toggle_indices = [
            parse_ints(toggle_match.group(1))
            for toggle_match in TOGGLES_RE.finditer(toggles_str)
        ]
        toggle_masks = [bit_mask(indices) for indices in toggle_indices]

        joltages = parse_ints(joltages_str)
        return Machine(target, toggle_masks, toggle_indices, joltages)

    def min_presses1(self) -> int:
        for toggle in self.toggle_masks:
            if toggle == self.target:
                return 1

        for n in range(2, len(self.toggle_masks) + 1):
            for combo in combinations(self.toggle_masks, n):
                if reduce(xor, combo) == self.target:
                    return n

        raise RuntimeError("Couldn't find a solution!")

    def min_presses2(self) -> int:
        initial = SearchState(0, self.joltages, self.toggle_indices)
        heap = [initial]
        while heap:
            state = heapq.heappop(heap)
            print(state)
            if state.solved():
                return state.move_count
            for successor in state.successors():
                heapq.heappush(heap, successor)

        raise RuntimeError("Could not solve!")

    def min_presses_linalg(self) -> int:
        n_toggles = len(self.toggle_indices)
        n_bits = len(self.joltages)

        # Build A: (n_bits × n_toggles) 0/1 matrix where A[bit][toggle] = 1 if
        # that toggle covers that bit position.
        A = [[0] * n_toggles for _ in range(n_bits)]
        for c, toggle in enumerate(self.toggle_indices):
            for r in toggle:
                A[r][c] = 1

        x_particular, null_vectors = column_hnf(A, self.joltages)

        def search(x: list[int], depth: int) -> int:
            if depth == len(null_vectors):
                return sum(x)

            nv = null_vectors[depth]

            # Find the integer range of t such that x + t*nv >= 0 for all components
            t_min, t_max = -10**9, 10**9
            for i, coeff in enumerate(nv):
                if coeff > 0:
                    # x[i] + t*coeff >= 0  →  t >= ceil(-x[i] / coeff)
                    t_min = max(t_min, -(x[i] // coeff))
                elif coeff < 0:
                    # x[i] + t*coeff >= 0  →  t <= floor(x[i] / -coeff)
                    t_max = min(t_max, x[i] // (-coeff))

            if t_min > t_max:
                return 10**9

            return min(
                search([x[i] + t * nv[i] for i in range(n_toggles)], depth + 1)
                for t in range(t_min, t_max + 1)
            )

        return search(x_particular, 0)

    def min_presses_joltages(self) -> int:
        target = np.array(self.joltages, dtype=int)
        matrix = np.zeros((len(self.toggle_indices), len(self.joltages)), dtype=bool)

        # toggles will be sorted in reverse length order
        for r, toggle in enumerate(sorted(self.toggle_indices, key=len, reverse=True)):
            matrix[r, toggle] = True

        MAX_INT = 1_000_000

        def minimize(target: np.ndarray, matrix: np.ndarray) -> int:
            if not target.any():
                return 0
            elif len(matrix) == 0:
                return MAX_INT

            sums = matrix.sum(axis=1)
            candidates: list[int] = []
            for r, row_sum in enumerate(sums):
                if row_sum != sums[0]:
                    break
                toggle = matrix[r]
                count = target[toggle].min()
                for c in range(count, 0, -1):
                    res = minimize(target - toggle * c, np.delete(matrix, r, axis=0))
                    if res != MAX_INT:
                        candidates.append(c + res)
                        break
            if candidates and (winner := min(candidates)) < MAX_INT:
                return winner
            return minimize(target, matrix[sums < sums[0]])

        return int(minimize(target, matrix))


def main():
    with Path(sys.argv[1]).open() as f:
        machines = [Machine.parse(line) for line in f.readlines()]

    print(sum(m.min_presses1() for m in machines))
    # print(sum(m.min_presses2() for m in machines))

    print(
        Machine.parse(
            "[.###.#] (0,1,2,3,4) (0,3,4) (0,1,2,4,5) (1,2) {10,11,11,5,10,5}"
        ).min_presses_joltages()
    )
    print(
        Machine.parse(
            "[.###.#] (0,1,2,3,4) (0,3,4) (0,1,2,4,5) (1,2) {10,11,11,5,10,5}"
        ).min_presses_linalg()
    )
    # print(sum(m.min_presses_linalg() for m in machines))


if __name__ == "__main__":
    main()
