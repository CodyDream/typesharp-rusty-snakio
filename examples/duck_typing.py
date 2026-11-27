"""Duck typing example: structural typing without explicit inheritance."""

from typing import Protocol
from typing import runtime_checkable


@runtime_checkable
class Quacker(Protocol):
    """Anything with a quack() method."""

    def quack(self) -> str: ...


def make_it_quack(x):
    # No annotation: duck typing inferred from x.quack().
    return x.quack()


def check(o):
    # Two structural tests: an attribute check and a protocol check.
    return hasattr(o, "quack") and isinstance(o, Quacker)


class Duck:
    """A concrete duck that happens to satisfy Quacker."""

    def quack(self) -> str:
        return "quack!"


if __name__ == "__main__":
    d = Duck()
    print(make_it_quack(d))
    print(check(d))
