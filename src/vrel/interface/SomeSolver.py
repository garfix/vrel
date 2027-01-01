from abc import ABC, abstractmethod

from vrel.entity.Atom import Atom


class SomeSolver(ABC):

    @abstractmethod
    def solve(self, atoms: list[Atom]) -> list[dict]:
        pass

    # Same as `solve` but returns the first result, or None
    @abstractmethod
    def find_first(self, atoms: list[Atom], binding: dict = {}) -> dict | None:
        pass
