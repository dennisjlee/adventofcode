import re
import sys
from pathlib import Path
from typing import NamedTuple, Protocol


class Button(Protocol):
    def press(self, value: int) -> int:
        ...


class Octal(NamedTuple):
    def press(self, value: int) -> int:
        return int(f"{value:o}")


class Backspace(NamedTuple):
    def press(self, value: int) -> int:
        return value // 10
        

class Append(NamedTuple):
    number: int

    def press(self, value: int) -> int:
        factor = 10 if self.number < 10 else 100  # NOTE: not generalized
        return value * factor + self.number


class Multiply(NamedTuple):
    number: int

    def press(self, value: int) -> int:
        return value * self.number


class Divide(NamedTuple):
    number: int

    def press(self, value: int) -> int:
        return value // self.number


class Replace(NamedTuple):
    n1: str
    n2: str

    def press(self, value: int) -> int:
        return int(str(value).replace(self.n1, self.n2))


NUMERIC_REGEX = re.compile(r"\[([\*/])?(\d+)(?:->(\d+))?\]")


def parse_button(s: str) -> Button:
    match s:
        case "[oct]":
            return Octal()
        case "[bksp]":
            return Backspace()
        case numeric:
            m = NUMERIC_REGEX.match(numeric)
            if not m:
                raise ValueError(f"regex parse error: {numeric}")
            match m.groups():
                case (None, number, None):
                    return Append(int(number))
                case (op, number, None):
                    match op:
                        case "*":
                            return Multiply(int(number))
                        case "/":
                            return Divide(int(number))
                        case _:
                            raise ValueError("parse error: {numeric}")
                case (None, number1, number2):
                    return Replace(number1, number2)

    raise ValueError(f"parse error: {numeric}")


def main():
    with Path(sys.argv[1]).open() as f:
        buttons = [parse_button(w) for w in f.read().strip().split()]

    part1(buttons)
    part2(buttons)


def part1(buttons: list[Button]):
    all_reachable = {0}
    last_reachable = {0}
    for _ in range(3):
        new_reachable = set()
        for n in last_reachable:
            for b in buttons:
                n_prime = b.press(n)
                if n_prime not in all_reachable:
                    new_reachable.add(n_prime)
                    all_reachable.add(n_prime)
        last_reachable = new_reachable

    print(sum(all_reachable))


def part2(buttons: list[Button]):
    all_reachable = {0}
    last_reachable = {0}
    while last_reachable:
        new_reachable = set()
        for n in last_reachable:
            for b in buttons:
                n_prime = b.press(n)
                if n_prime < 10000 and n_prime not in all_reachable:
                    new_reachable.add(n_prime)
                    all_reachable.add(n_prime)
        last_reachable = new_reachable

    print(sum(all_reachable))


if __name__ == "__main__":
    main()
