import math
import re
import sys
from collections.abc import Generator
from functools import cached_property
from itertools import combinations_with_replacement, permutations
from pathlib import Path


class Barcode:
    regex: re.Pattern

    def __init__(self, regex: re.Pattern):
        self.regex = regex

    @staticmethod
    def parse(raw_barcode: str) -> Barcode:
        return Barcode(re.compile(raw_barcode.strip().replace("?", ".")))

    @cached_property
    def pattern_length(self) -> int:
        return len(self.regex.pattern)

    @cached_property
    def unique_letters(self) -> set[str]:
        return {c for c in self.regex.pattern} - {"."}

    def matches(self, instructions: str) -> bool:
        n = len(instructions)
        target = instructions * math.ceil(self.pattern_length / n)
        return self.regex.match(target) is not None

    def min_instruction_length_brute_force(self) -> int:
        if len(self.unique_letters) == 0:
            return 1
        for length in range(len(self.unique_letters), self.pattern_length):
            for instructions in self.combos(length):
                if self.matches(instructions):
                    return length
        return (
            self.pattern_length
        )  # worst case we could just match the pattern exactly!

    def combos(self, length: int) -> Generator[str]:
        if len(self.unique_letters) > length:
            raise ValueError("Impossible!")
        for combination in combinations_with_replacement(self.unique_letters, length):
            if set(combination) == self.unique_letters:
                for permutation in permutations(combination):
                    yield "".join(permutation)

    def min_instruction_length(self) -> int:
        if len(self.unique_letters) == 0:
            return 1
        for length in range(len(self.unique_letters), self.pattern_length):
            candidate: list[str | None] = [None] * length
            for offset in range(length):
                for c in self.unique_letters:
                    if self.compatible(c, offset, length):
                        candidate[offset] = c
                        break
                else:
                    break
            else:
                return length

        return (
            self.pattern_length
        )  # worst case we could just match the pattern exactly!

    def compatible(self, c: str, offset: int, stride: int) -> bool:
        for i in range(offset, self.pattern_length, stride):
            pattern_char = self.regex.pattern[i]
            if pattern_char != "." and pattern_char != c:
                return False
        return True


def main():
    with Path(sys.argv[1]).open() as f:
        lines = f.readlines()
        barcodes = [Barcode.parse(l) for l in lines]
        mega_barcode = Barcode.parse("".join(l.strip() for l in lines))

    # print(sum(b.min_instruction_length_brute_force() for b in barcodes))
    print(sum(b.min_instruction_length() for b in barcodes))
    print(mega_barcode.min_instruction_length())


if __name__ == "__main__":
    main()
