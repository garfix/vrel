from vrel.core.functions.terms import has_variables
from vrel.core.functions.unification import unification
from vrel.entity.Atom import Atom
from vrel.entity.BindingResult import BindingResult
from vrel.entity.ExecutionContext import ExecutionContext
from vrel.entity.Relation import Parameter, Relation
from vrel.entity.Variable import Variable
from vrel.interface.SomeModule import SomeModule


class PlainReadWriteModule(SomeModule):
    """
    A flexible storage that accepts any relation, and no relation needs to be specified
    """

    # the atoms, by predicate
    atoms: dict[str, list[Atom]]

    def __init__(self, atoms: list[tuple] = []) -> None:
        super().__init__()

        self.atoms = {}
        for atom in atoms:
            self.add_atom(atom)

    def select(self, relation: Relation, columns: list[str], values: list[str]):
        return self.query(relation, values)

    def insert(self, relation: Relation, columns: list[str], values: list[str]):
        self.add_atom(Atom(relation.predicate, *values))

    def add_atom(self, atom: Atom):

        if atom.predicate not in self.atoms:
            self.atoms[atom.predicate] = []
        self.atoms[atom.predicate].append(atom)

        if has_variables(atom.arguments):
            raise Exception(f"Atom should be bound: {atom.arguments}")

    def remove_atom(self, atom: Atom):
        remaining = []
        for stored_atom in self.atoms.get(atom.predicate, []):
            if unification(stored_atom, atom, {}, self.same_as_handler) is None:
                remaining.append(stored_atom)
        self.atoms[atom.predicate] = remaining

    def query(self, relation: Relation, arguments: list) -> list[list]:

        if relation.predicate not in self.atoms:
            return BindingResult([])

        a = Atom(relation.predicate, *arguments)

        results = []
        for atom in self.atoms[relation.predicate]:
            u = unification(atom, a, {}, self.same_as_handler)
            if u is not None:
                results.append(u)

        return BindingResult(results)

    def clear(self):
        self.atoms = {}
