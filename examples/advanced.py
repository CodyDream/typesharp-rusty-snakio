"""Advanced bookstore report: structural typing with many VibeIR features."""

from typing import Protocol
from typing import runtime_checkable


@runtime_checkable
class Reportable(Protocol):
    """Anything with a count attribute and a summary() method."""

    count: int

    def summary(self) -> str: ...


class Book:
    """One catalogue title."""

    def __init__(self, title: str, copies: int = 1) -> None:
        self.title = title
        self.count = copies

    def summary(self) -> str:
        tag = "many" if self.count > 1 else "one"
        return f"{self.title}: {tag} ({self.count})"

    def __str__(self) -> str:
        return f"Book({self.title})"


class Bundle:
    """A named pack of titles on one shelf."""

    def __init__(self, name: str, shelf: str, copies: int = 1) -> None:
        self.name = name
        self.shelf = shelf
        self.count = copies

    def summary(self) -> str:
        return f"{self.name}/{self.shelf}"

    def __str__(self) -> str:
        return f"Bundle({self.name})"


def describe(item: Reportable) -> str:
    # Duck typing: only count and summary() are required.
    return f"{item.summary()} ({item.count})"


def grade(count: int) -> str:
    if count >= 3:
        return "high"
    elif count == 2:
        return "medium"
    else:
        return "low"


def main() -> None:
    catalogue = [Book("Dune"), Book("Neuromancer", 2)]
    titles = ["Dune", "Neuromancer"]  # list literal used as a lookup
    prices = {"Dune": 12, "Neuromancer": 10}  # dict literal lookup table
    counts = [item.count for item in catalogue if item.count > 0]
    ranked = sorted(catalogue, key=lambda item: item.count)
    total = sum(counts)
    bundle = Bundle("Favorites", "SciFi", 3)
    print(f"Report: {len(catalogue)} items, {total} copies")
    for item in ranked:
        print(f"{grade(item.count)}: {describe(item)} x{item.count * 2}")
    print(describe(bundle))
    print(f"range={min(counts[0], counts[1])}..{max(counts[0], counts[1])} titles={len(titles)}")


if __name__ == "__main__":
    main()
