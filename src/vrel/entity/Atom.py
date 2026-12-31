from __future__ import annotations
from dataclasses import dataclass, replace
from vrel.entity.Id import Id
from vrel.entity.Sentinel import Sentinel
from vrel.entity.Variable import Variable

MODIFIER_POSITION_PRE = "modifier pre"
MODIFIER_POSITION_POST = "modifier post"
MODIFIER_POSITION_ANYWHERE = "modifier"


@dataclass(frozen=True)
class Modifier:
    atom: Atom
    position: str

    def with_atom(self, atom: Atom) -> Modifier:
        return replace(self, atom=atom)


class Atom:
    predicate: str
    arguments: list
    modifiers: list[Modifier]
    determiner: Atom | None
    exec: list[Atom]

    def __init__(self, *args):
        self.arguments = []
        self.modifiers = []
        self.determiner = None
        self.exec = []

        if len(args) < 1:
            raise Exception("Atom must have at least a predicate")

        if isinstance(args[0], str):
            self.predicate = args[0]
        else:
            raise Exception(f"Arg 1 must hold the predicate: {args}")

        for arg in args[1:]:
            if isinstance(arg, (Atom, Id, float, int, str, Variable, list, Sentinel)):
                self.arguments.append(arg)
            else:
                raise Exception(f"Unknown argument type: {arg}")

    def copy(self) -> Atom:
        """
        All copies are made here. Use the `with_` functions for a copy with a change.
        The fields are written out for speed
        """
        a = Atom(self.predicate)
        a.arguments = self.arguments
        a.modifiers = self.modifiers
        a.determiner = self.determiner
        a.exec = self.exec
        return a

    def apply_to_each_atom(self, func):
        a = self.copy()
        a.arguments = [func(arg) for arg in a.arguments]
        a.modifiers = [mod.with_atom(func(mod.atom)) for mod in self.modifiers]
        if self.determiner is not None:
            a.determiner = func(self.determiner)
        a.exec = [func(command) for command in a.exec]
        return a

    def flatten(self):
        a = Atom(self.predicate)
        a.arguments = self.arguments
        return a

    def with_arguments(self, arguments: list):
        a = self.copy()
        a.arguments = arguments
        return a

    def with_modifiers(self, modifiers: list[Modifier]):
        a = self.copy()
        a.modifiers = modifiers
        return a

    def with_execute(self, atoms: list[Atom]):
        a = self.copy()
        a.exec = atoms
        return a

    def with_determiner(self, determiner: Atom | None):
        a = self.copy()
        a.determiner = determiner
        return a

    def mod(self, atom: Atom, position: str = MODIFIER_POSITION_ANYWHERE):
        if not isinstance(atom, Atom):
            raise Exception(f"Is not an atom: {atom}")

        return self.with_modifiers([*self.modifiers, Modifier(atom, position)])

    def get_modifier_atoms(self):
        return list(map(lambda mod: mod.atom, self.modifiers))

    def get_modifiers_by_term(self, term: any) -> list[Modifier]:
        from vrel.core.functions.terms import contains

        result = []
        for modifier in self.modifiers:
            # if contains(modifier.atom, term):
            if len(modifier.atom.arguments) > 0 and modifier.atom.arguments[0] == term:
                result.append(modifier)
        return result

    def __eq__(self, value):
        return (
            isinstance(value, Atom)
            and self.predicate == value.predicate
            and self.arguments == value.arguments
            and self.modifiers == value.modifiers
            and self.determiner == value.determiner
            and self.exec == value.exec
        )

    def __repr__(self):
        """
        This is the debug representation of the atom
        """
        from vrel.core.functions.terms import format_term

        return format_term(self)
