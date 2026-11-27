"""Alternate structural typing demo."""
from typing import Protocol


class Flyer(Protocol):
    speed: int
    def fly(self) -> str: ...


def describe(f):
    # inferred duck: uses f.fly() and f.speed
    return f"{f.fly()} at speed {f.speed}"


def has_fly(o):
    return hasattr(o, "fly")


class Sparrow:
    speed = 12
    def fly(self) -> str:
        return "chirp"


if __name__ == "__main__":
    s = Sparrow()
    print(describe(s))
    print(has_fly(s))
