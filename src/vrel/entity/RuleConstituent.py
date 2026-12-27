from __future__ import annotations
from dataclasses import dataclass
from vrel.core.constants import SYN_FUNCTION_PRED
from vrel.entity.PositionType import PositionType


class RuleConstituent:
    predicate: str
    arguments: list[str]
    position_type: PositionType
    optional: bool
    separator: bool
    hash: int
    # the function of this phrase: `sub:np(E1)`
    syntactic_function: str | None
    # functions of entities that are not expressed in the phrase: `tell(sub:E1, E2) -> ...` => {"sub": "E1"}
    implied_syntactic_functions: dict[str, str]

    def __init__(
        self,
        predicate: str,
        arguments: list[str],
        position_type: PositionType,
        optional: bool = False,
        separator: bool = False,
        syntactic_function: str | None = None,
        implied_syntactic_functions: dict[str, str] | None = None,
    ):
        self.predicate = predicate
        self.arguments = arguments
        self.position_type = position_type
        self.optional = optional
        self.separator = separator
        self.syntactic_function = syntactic_function
        self.implied_syntactic_functions = implied_syntactic_functions or {}

        h = [c for c in arguments] + [self.predicate, self.position_type, self.syntactic_function]
        h += self.implied_syntactic_functions.items()
        self.hash = hash(tuple(h))

    def equals(self, other: RuleConstituent):
        if self.predicate != other.predicate:
            return False

        if len(self.arguments) != len(other.arguments):
            return False

        if self.position_type != other.position_type:
            return False

        return True

    def is_participant(self) -> bool:
        """
        Is the entity of this phrase a participant in the clause?
        """
        return self.syntactic_function not in [None, SYN_FUNCTION_PRED]

    def __str__(self) -> str:
        labels = {argument: function + ":" for function, argument in self.implied_syntactic_functions.items()}
        return (
            (self.syntactic_function + ":" if self.syntactic_function else "")
            + self.predicate
            + "("
            + ", ".join([labels.get(argument, "") + argument for argument in self.arguments])
            + ")"
        )
