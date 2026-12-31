from dataclasses import dataclass

ANONYMOUS = "_"


@dataclass(frozen=True)
class Variable:

    name: str

    def is_anonymous(self) -> bool:
        """
        `_` can be anything. Each `_` is a different variable, and it is never bound
        """
        return self.name == ANONYMOUS

    def __repr__(self) -> str:
        return self.name

    def __eq__(self, value):
        return isinstance(value, Variable) and self.name == value.name
