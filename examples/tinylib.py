"""tinylib: tiny geometry shapes plus aggregate statistics over them."""

from typing import Protocol
from typing import runtime_checkable

# Public constant: a convenient shared value for library callers.
PI = 3.14159


@runtime_checkable
class Measurable(Protocol):
    """Any object that exposes a length and can compute an area."""

    length: float

    def area(self) -> float: ...


# Every shape stores a name and a length in its constructor.
class Rectangle:
    """An axis-aligned rectangle with a default height."""

    length: float

    def __init__(self, name: str, width: float, height: float = 2.0) -> None:
        self.name = name
        self.width = width
        self.height = height
        self.length = width + width + height + height  # perimeter

    def area(self) -> float:
        # Area is simply width times height.
        return self.width * self.height

    def __str__(self) -> str:
        return f"Rectangle({self.name})"


class Circle:
    """A circle described by its radius."""

    length: float

    def __init__(self, name: str, radius: float = 1.0) -> None:
        self.name = name
        self.radius = radius
        self.length = radius * 6.28318  # circumference: 2 * PI * radius

    def area(self) -> float:
        return 3.14159 * self.radius * self.radius

    def __str__(self) -> str:
        return f"Circle({self.name})"


# ---- aggregate library functions -----------------------------------------


def total_area(shapes: list[Rectangle]) -> float:
    # Accumulate the area of every shape in the collection.
    total = 0.0
    for shape in shapes:  # a plain loop stays readable in every target
        total = total + shape.area()
    return total


def largest_by_area(shapes: list[Rectangle]) -> Rectangle:
    # Keep the shape with the greatest area.
    winner = Rectangle("", 0.0, 0.0)  # neutral starting value
    for shape in shapes:  # a simple scan works in every language
        if shape.area() > winner.area():
            winner = shape
    return winner


def describe(shapes: list[Rectangle]) -> str:
    """Return a short, deterministic human-readable summary."""
    # Only string fields are interpolated, so output is identical everywhere.
    names = [shape.name for shape in shapes]
    flags = sorted([1 for shape in shapes if shape.area() > 5.0], key=lambda flag: 0)
    count = sum(1 for shape in shapes if shape.area() > 5.0)  # integer sum
    size = "large" if count > 1 else "small"  # conditional expression
    winner = largest_by_area(shapes)
    return f"{size}: {names[0]} + {names[1]} -> {winner.name} ({len(flags)})"


def main() -> None:
    shapes = [Rectangle("rect", 3.0), Rectangle("wide", 4.0), Rectangle("sq", 1.0, 1.0)]
    print(describe(shapes))


if __name__ == "__main__":
    main()
