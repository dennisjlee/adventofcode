from collections.abc import Callable
import operator
from typing import NamedTuple

from adventofcode.shared import input_path


class Instruction(NamedTuple):
    op: Callable[[int, int], int]
    operand: int
    condition: Callable[[int], bool] | None

    @staticmethod
    def parse(line: str) -> Instruction:
        tokens = line.strip().split()
        condition: Callable[[int], bool] | None = None
        if len(tokens) == 9:
            condition_op = operator.lt if tokens[7] == "<" else operator.gt
            condition_operand = int(tokens[8])
            condition = lambda acc: condition_op(acc, condition_operand)
        if tokens[3] == "+":
            op = operator.add
            operand = int(tokens[4])
        else:
            op = operator.sub
            operand = int(tokens[2])

        return Instruction(op, operand, condition)

    def execute(self, acc: int) -> int:
        if not self.condition or self.condition(acc):
            return self.op(self.operand, acc)

        return acc


def main():
    with input_path().open() as f:
        instructions = [Instruction.parse(line) for line in f]

    acc = 2026
    for instr in instructions:
        acc = instr.execute(acc)
    print(acc)

if __name__ == "__main__":
    main()
