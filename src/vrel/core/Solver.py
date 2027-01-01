from vrel.core.functions.terms import bind_variables, flatten, get_variables
from vrel.core.functions.results import tuple_results_to_bindings
from vrel.core.functions.unification import unification
from vrel.core.constants import DISJUNCTION
from vrel.entity.Atom import Atom
from vrel.entity.BindingResult import BindingResult
from vrel.entity.Premises import Premises
from vrel.entity.Relation import Relation
from vrel.entity.Situation import Situation
from vrel.entity.Variable import Variable
from vrel.interface.SomeLogger import SomeLogger
from vrel.interface.SomeModel import SomeModel
from vrel.interface.SomeSolver import SomeSolver
from vrel.entity.ExecutionContext import ExecutionContext


class Solver(SomeSolver):

    model: SomeModel
    logger: SomeLogger
    # if there is one, it tells which facts are different from reality: some are added, and some are removed
    # it is kept here, and not in the model, so it only exists as long as this solver is used
    # each relation gets this solver in its context, so the rules use the same situation
    situation: Situation | None
    # if there are any, only these facts are used, and not the stored facts
    premises: Premises | None

    def __init__(self, model: SomeModel, logger: SomeLogger = None, situation: Situation = None, premises: Premises = None) -> None:
        self.model = model
        self.logger = logger
        self.situation = situation
        self.premises = premises

    def solve(self, atoms: Atom | list[Atom]) -> list[dict]:
        if not isinstance(atoms, list):
            raise Exception("Solver can only solve lists of atoms, this is not a list: " + str(atoms))

        return self.solve_rest(atoms, {})

    def solve_rest(self, atoms: list[Atom], binding: dict = {}) -> list[dict]:
        if len(atoms) == 0:
            return [binding]
        else:
            result = []
            bindings = self.solve_single(atoms[0], binding)
            for b in bindings:
                result.extend(self.solve_rest(atoms[1:], b))
            return result

    def find_first(self, atoms: list[Atom], binding: dict = {}) -> dict | None:
        """
        Same as `solve`, but stops at the first result. Returns None if there isn't any
        """
        if len(atoms) == 0:
            return binding

        for b in self.solve_single(atoms[0], binding):
            result = self.find_first(atoms[1:], b)
            if result is not None:
                return result

        return None

    def solve_single(self, atom: Atom, binding: dict):

        if not isinstance(atom, Atom):
            raise Exception("Solver can only solve atoms, this is not an atom: " + str(atom))

        if atom.predicate == DISJUNCTION:
            return self.solve_disjunction(atom.arguments[0], binding)

        # handle infinite recursion
        stack_overflow_handler = self.model.get_stack_overflow_handler()
        if stack_overflow_handler.check_stack(atom):
            return []

        result = self.solve_for_all_relations(atom, binding)

        # handle infinite recursion
        stack_overflow_handler.remove(atom)

        return result

    def solve_disjunction(self, disjuncts: list[list[Atom]], binding: dict):

        for disjunct in disjuncts:
            results = self.solve_rest(disjunct, binding)
            if len(results) > 0:
                return results
        return []

    def solve_for_all_relations(self, atom: Atom, binding: dict):
        predicate = atom.predicate
        bound_arguments = bind_variables(atom.arguments, binding)

        relations = self.model.find_relations(predicate)
        if len(relations) == 0:
            raise Exception("No relation called '" + predicate + "' available in the model")

        results = []

        for relation in relations:
            if self.situation is None:
                # reality: all facts that are found
                self.add_results(self.find_values(relation, bound_arguments, binding), results)
            else:
                # an imagined situation: the facts that are found, without the ones that are removed in it ...
                self.add_results(self.find_remaining_values(relation, bound_arguments, binding), results)

        if self.situation is not None:
            # ... and with the ones that are added in it; these are not stored in any module
            added = self.situation.added.get(predicate, [])
            self.add_results(self.match_facts(added, predicate, bound_arguments, binding), results)

        return results

    # deduplicates the results
    def add_results(self, out_bindings: list[dict], results: list[dict]):
        for out_binding in out_bindings:
            if out_binding not in results:
                results.append(out_binding)

    # the results of the relation, or the premises that match it
    def find_values(self, relation: Relation, bound_arguments: list, binding: dict) -> list[dict]:
        if self.premises is not None and self.premises.replaces(relation):
            return self.match_facts(self.premises.facts, relation.predicate, bound_arguments, binding)
        return self.find_relation_values(relation, bound_arguments, binding)

    # the results of the relation, except for the facts that are removed in the situation
    def find_remaining_values(self, relation: Relation, bound_arguments: list, binding: dict) -> list[dict]:
        removed = self.situation.removed.get(relation.predicate, [])
        if len(removed) == 0:
            return self.find_values(relation, bound_arguments, binding)

        # the value of `_` is needed to recognize the fact
        arguments = []
        for i, argument in enumerate(bound_arguments):
            is_anonymous = isinstance(argument, Variable) and argument.is_anonymous()
            arguments.append(Variable(f"$removed{i}") if is_anonymous else argument)

        results = []
        for result in self.find_values(relation, arguments, binding):
            fact = Atom(relation.predicate, *bind_variables(arguments, result))
            if not self.is_removed(fact, removed):
                results.append({name: value for name, value in result.items() if not name.startswith("$removed")})
        return results

    def is_removed(self, fact: Atom, removed: list[Atom]) -> bool:
        for removed_fact in removed:
            if unification(removed_fact, fact, {}, self.model.get_same_as_handler()) is not None:
                return True
        return False

    def match_facts(self, facts: list[Atom], predicate: str, bound_arguments: list, binding: dict) -> list[dict]:
        pattern = Atom(predicate, *bound_arguments)
        out_bindings = []
        for fact in facts:
            fact_binding = unification(fact, pattern, {}, self.model.get_same_as_handler())
            if fact_binding is not None:
                out_bindings.append(binding | fact_binding)
        return out_bindings

    def find_relation_values(self, relation: Relation, bound_arguments: list, binding: dict) -> list[dict]:

        predicate = relation.predicate
        context = ExecutionContext(relation, self, self.model, self.logger)

        # call the relation's query function
        out_values = relation.query_function(bound_arguments, context)

        if isinstance(out_values, BindingResult):

            # note: only one predicate can have a BindingResult
            completed_values = [binding | out_value for out_value in out_values]
            out_bindings = list(completed_values)

        elif isinstance(out_values, list):

            if len(out_values) > 0:
                if not isinstance(out_values[0], list) and not isinstance(out_values[0], tuple):
                    raise Exception("The results of '" + predicate + "' should be lists or tuples")
                if len(out_values[0]) != len(bound_arguments):
                    raise Exception(
                        f"The number of arguments in the results of '{predicate}' is {str(len(out_values[0]))} and should be {len(bound_arguments)}"
                    )

            out_bindings = tuple_results_to_bindings(
                predicate, bound_arguments, out_values, binding, self.model.get_same_as_handler()
            )

        else:
            raise Exception("The result of '" + predicate + "' should be a list")

        return out_bindings

    def write_atom(self, atom: Atom):

        predicate = atom.predicate
        flat = flatten(atom)

        if not isinstance(atom, Atom):
            raise Exception(f"Solver only writes atoms, and this is not an atom: {atom}")

        relations = self.model.find_relations(predicate)
        if len(relations) == 0:
            raise Exception("No relation called '" + predicate + "' available in the model")

        if len(get_variables(flat)) > 0:
            raise Exception(f"'{predicate}' attempts to persist a variable: {flat}")

        # print("WRITE", atom)

        # in a situation, the fact is only imagined: the modules don't store it
        if self.situation is not None:
            self.situation.add(Atom(predicate, *flat))
            return

        for relation in relations:
            if relation.write_function is not None:
                context = ExecutionContext(relation, self, self.model, self.logger)
                relation.write_function(flat, context)

    def remove_atom(self, atom: Atom):
        if len(get_variables(atom)) > 0:
            raise Exception(f"Can't remove an atom with a variable: {atom}")

        # in a situation, the fact is only left out: the modules keep it
        if self.situation is not None:
            self.situation.remove(atom)
            return

        relations = [
            relation for relation in self.model.find_relations(atom.predicate) if relation.remove_function is not None
        ]
        if len(relations) == 0:
            raise Exception(f"No relation called '{atom.predicate}' that can remove facts, available in the model")

        for relation in relations:
            context = ExecutionContext(relation, self, self.model, self.logger)
            relation.remove_function(atom.arguments, context)

    def write_atoms(self, atoms: list[Atom]):
        for atom in atoms:
            self.write_atom(atom)
