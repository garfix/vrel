from vrel.core.Solver import Solver
from vrel.core.functions.terms import bind_variables, flatten, get_variables
from vrel.core.functions.are_equal import are_equal
from vrel.core.functions.unification import unification
from vrel.core.functions.variables import reify
from vrel.entity.Atom import Atom
from vrel.entity.BindingResult import BindingResult
from vrel.entity.Relation import Parameter, Relation
from vrel.entity.Situation import Situation
from vrel.entity.Variable import Variable
from vrel.interface.SomeModule import SomeModule
from vrel.entity.ExecutionContext import ExecutionContext
from vrel.entity.OrderedSet import OrderedSet
from vrel.module.transform.query import make_query
from vrel.module.transform.storage import create_records


class CoreModule(SomeModule):

    def __init__(self) -> None:
        super().__init__()
        self.add_relation(
            Relation("equals", parameters=[Parameter("op1", any), Parameter("op1", any)], query_function=self.equals)
        ),
        self.add_relation(
            Relation(
                "not_equals",
                parameters=[Parameter("op1", any), Parameter("op1", any)],
                query_function=self.not_equals,
            )
        ),
        self.add_relation(
            Relation(
                "greater_than",
                parameters=[Parameter("op1", any), Parameter("op2", any)],
                query_function=self.greater_than,
            )
        ),
        self.add_relation(
            Relation(
                "less_than",
                parameters=[Parameter("term1", any), Parameter("term2", any)],
                query_function=self.less_than,
            )
        ),
        self.add_relation(
            Relation(
                "multiply",
                parameters=[Parameter("op1", float), Parameter("op2", float), Parameter("result", float)],
                query_function=self.multiply,
            )
        ),
        self.add_relation(
            Relation(
                "arg_min",
                parameters=[
                    Parameter("result_entity", Variable),
                    Parameter("result_min", float),
                    Parameter("body", list[Atom]),
                    Parameter("function", list[Atom]),
                ],
                query_function=self.arg_min,
            )
        ),
        self.add_relation(
            Relation(
                "arg_max",
                parameters=[
                    Parameter("result_entity", Variable),
                    Parameter("result_max", float),
                    Parameter("body", list[Atom]),
                    Parameter("function", list[Atom]),
                ],
                query_function=self.arg_max,
            )
        ),
        self.add_relation(
            Relation(
                "sum",
                parameters=[Parameter("result", Variable), Parameter("var", Variable), Parameter("body", list[Atom])],
                query_function=self.sum,
            )
        ),
        self.add_relation(
            Relation(
                "avg",
                parameters=[Parameter("result", Variable), Parameter("var", Variable), Parameter("body", list[Atom])],
                query_function=self.avg,
            )
        ),
        self.add_relation(
            Relation(
                "percentage",
                parameters=[
                    Parameter("result", Variable),
                    Parameter("nominator", list[Atom]),
                    Parameter("denonimator", list[Atom]),
                ],
                query_function=self.percentage,
            )
        ),
        self.add_relation(
            Relation(
                "count",
                parameters=[Parameter("result", Variable), Parameter("body", list[Atom])],
                query_function=self.count,
            )
        ),
        self.add_relation(
            Relation(
                "not",
                parameters=[Parameter("body", list[Atom])],
                query_function=self.not_function,
            )
        ),
        self.add_relation(
            Relation("not_empty", parameters=[Parameter("list", list)], query_function=self.not_empty)
        ),
        self.add_relation(
            Relation("let", parameters=[Parameter("var", Variable), Parameter("term", any)], query_function=self.let)
        ),
        self.add_relation(
            Relation(
                "det_equals",
                parameters=[
                    Parameter("", None),
                    Parameter("combined", list[Atom]),
                    Parameter("number", int),
                ],
                query_function=self.determiner_equals,
            )
        ),
        self.add_relation(
            Relation(
                "det_greater_than",
                parameters=[
                    Parameter("", None),
                    Parameter("combined", list[Atom]),
                    Parameter("number", int),
                ],
                query_function=self.determiner_greater_than,
            )
        ),
        self.add_relation(
            Relation(
                "det_less_than",
                parameters=[
                    Parameter("", None),
                    Parameter("combined", list[Atom]),
                    Parameter("number", int),
                ],
                query_function=self.determiner_less_than,
            )
        ),
        self.add_relation(
            Relation(
                "det_all",
                parameters=[
                    Parameter("quantVar", Variable),
                    Parameter("range", list[Atom]),
                    Parameter("body", list[Atom]),
                ],
                query_function=self.determiner_all,
            )
        ),
        self.add_relation(
            Relation(
                "det_none",
                parameters=[
                    Parameter("", None),
                    Parameter("combined", list[Atom]),
                    Parameter("number", int),
                ],
                query_function=self.determiner_none,
            )
        ),
        self.add_relation(
            Relation(
                "exec",
                # NB: can have multiple bodies
                parameters=[
                    Parameter("body", list[Atom]),
                ],
                query_function=self.exec,
            )
        ),
        self.add_relation(
            Relation(
                "and",
                # NB: can have multiple bodies
                parameters=[
                    Parameter("body", list[Atom]),
                ],
                query_function=self.and_func,
            )
        ),
        self.add_relation(
            Relation(
                "scope",
                # NB: can have multiple bodies
                parameters=[
                    Parameter("body", list[Atom]),
                ],
                query_function=self.scope,
            )
        ),
        self.add_relation(
            Relation(
                "reify",
                parameters=[
                    Parameter("in", list[Atom]),
                    Parameter("out", list[Atom]),
                ],
                query_function=self.reify,
            )
        ),
        self.add_relation(
            Relation(
                "store",
                parameters=[
                    Parameter("body", list[Atom]),
                ],
                query_function=self.store,
            )
        ),
        self.add_relation(
            Relation(
                "remove",
                parameters=[
                    Parameter("body", list[Atom]),
                ],
                query_function=self.remove,
            )
        ),
        self.add_relation(
            Relation(
                "suppose",
                parameters=[
                    Parameter("actions", list[Atom]),
                    Parameter("query", list[Atom]),
                ],
                query_function=self.suppose,
            )
        ),
        self.add_relation(
            Relation(
                "$unification",
                parameters=[
                    Parameter("op1", any),
                    Parameter("op2", any),
                ],
                query_function=self.unification,
            )
        ),
        self.add_relation(
            Relation(
                "find_all",
                parameters=[
                    Parameter("body", list[Atom]),
                    Parameter("var", Variable),
                    Parameter("result", list),
                ],
                query_function=self.find_all,
            )
        ),
        self.add_relation(
            Relation(
                "find_one",
                parameters=[
                    Parameter("body", list[Atom]),
                    Parameter("var", Variable),
                    Parameter("result", any),
                ],
                query_function=self.find_one,
            )
        ),
        self.add_relation(
            Relation(
                "create_query",
                parameters=[
                    Parameter("in", list[Atom]),
                    Parameter("out", list[Atom]),
                ],
                query_function=self.create_query,
            )
        ),
        self.add_relation(
            Relation(
                "create_records",
                parameters=[
                    Parameter("in", list[Atom]),
                    Parameter("out", list[Atom]),
                ],
                query_function=self.create_records,
            )
        ),
        self.add_relation(
            Relation(
                "print",
                parameters=[Parameter("term", any)],
                query_function=self.print,
            )
        ),
        self.add_relation(
            Relation(
                "log",
                parameters=[
                    Parameter("name", str),
                    Parameter("value", any),
                ],
                query_function=self.log,
            )
        ),

    # ('equals', E1, E2)
    def equals(self, arguments: list, context: ExecutionContext) -> list[list]:

        e1 = arguments[0]
        e2 = arguments[1]

        if isinstance(e1, Variable):
            if isinstance(e2, Variable):
                raise Exception("== is called with two variables")
            else:
                return [[e2, e2]]
        else:
            if isinstance(e2, Variable):
                return [[e1, e1]]

        if are_equal(e1, e2, self.same_as_handler):
            return [[e1, e2]]
        return []

    # ('not_equals', E1, E2)
    def not_equals(self, arguments: list, context: ExecutionContext) -> list[list]:

        e1 = arguments[0]
        e2 = arguments[1]

        if isinstance(e1, Variable):
            if isinstance(e2, Variable):
                raise Exception("== is called with two variables")
            else:
                return [[e2, e2]]
        else:
            if isinstance(e2, Variable):
                return [[e1, e1]]

        if not are_equal(e1, e2, self.same_as_handler):
            return [[e1, e2]]
        return []

    # ('greater_than', E1, E2)
    # E1 and E2 must be bound
    def greater_than(self, arguments: list, context: ExecutionContext) -> list[list]:

        e1 = arguments[0]
        e2 = arguments[1]

        if isinstance(e1, Variable):
            raise Exception("> first argument is unbound")
        if isinstance(e2, Variable):
            raise Exception("> second argument is unbound")

        if e1 > e2:
            return [arguments]
        return []

    # ('less_than', E1, E2)
    # E1 and E2 must be bound
    def less_than(self, arguments: list, context: ExecutionContext) -> list[list]:

        e1 = arguments[0]
        e2 = arguments[1]

        if isinstance(e1, Variable):
            raise Exception("< first argument is unbound")
        if isinstance(e2, Variable):
            raise Exception("< second argument is unbound")

        if e1 < e2:
            return [arguments]
        return []

    # ('multiply', E1, E2, E3)
    # E3 is set to E1 * E2
    def multiply(self, arguments: list, context: ExecutionContext) -> list[list]:

        e1 = arguments[0]
        e2 = arguments[1]
        e3 = e1 * e2

        if isinstance(e1, Variable):
            raise Exception("* first argument is unbound")
        if isinstance(e2, Variable):
            raise Exception("* second argument is unbound")

        return [[None, None, e3]]

    # ('count', E1, [body-atoms])
    # returns the number of results of body-atoms in E1
    def count(self, arguments: list, context: ExecutionContext) -> list[list]:

        body = arguments[1]

        results = context.solver.solve(body)

        count = len(results)

        return [[count, None]]

    # ('sum', E1, E2, [body-atoms])
    # returns the sum of results of the values of E2 in body-atoms in E1
    def sum(self, arguments: list, context: ExecutionContext) -> list[list]:

        element_var = arguments[1]
        body = arguments[2]

        results = context.solver.solve(body)
        s = 0
        for result in results:
            s += result[element_var.name]

        return [[s, None, None]]

    # ('arg_min', E1, E2, [body-atoms])
    # returns the minimum value of results of the values of E2 in body-atoms in E1
    def arg_min(self, arguments: list, context: ExecutionContext) -> list[list]:

        min_var = arguments[0]
        element_var = arguments[1]
        body = arguments[2]
        function = arguments[3]

        results = context.solver.solve(body + function)

        if len(results) == 0:
            return []

        min = None
        entity = None
        for result in results:
            if min is None or result[element_var.name] < min:
                min = result[element_var.name]
                entity = result[min_var.name]

        return [[entity, min, None, None]]

    # ('arg_max', E1, E2, [body-atoms], [function])
    # returns the maximum value of results of the values of E2 in body-atoms in E1
    def arg_max(self, arguments: list, context: ExecutionContext) -> list[list]:

        max_var = arguments[0]
        element_var = arguments[1]
        body = arguments[2]
        function = arguments[3]

        results = context.solver.solve(body + function)

        if len(results) == 0:
            return []

        max = None
        entity = None
        for result in results:
            if max is None or result[element_var.name] > max:
                max = result[element_var.name]
                entity = result[max_var.name]

        return [[entity, max, None, None]]

    # ('avg', E1, E2, [body-atoms])
    # returns the average of results of the values of E2 in body-atoms in E1
    def avg(self, arguments: list, context: ExecutionContext) -> list[list]:

        element_var = arguments[1]
        body = arguments[2]

        results = context.solver.solve(body)

        if len(results) == 0:
            return []

        s = 0
        n = 0
        for result in results:
            s += result[element_var.name]
            n += 1

        average = s / n

        return [[average, None, None]]

    # ('percentage', E1, [nominator-atoms], [denominator-atoms])
    # returns the percentage of nominator-atoms in denominator-atoms
    def percentage(self, arguments: list, context: ExecutionContext) -> list[list]:

        nominator = arguments[1]
        denominator = arguments[2]

        nominator_results = context.solver.solve(nominator)
        denominator_results = context.solver.solve(denominator)

        if len(denominator_results) == 0:
            return []

        percentage = (len(nominator_results) / len(denominator_results)) * 100.0

        return [[percentage, None, None]]

    # ('not', [body-atoms])
    # if body-atoms returns values, not returns an empty list
    # otherwise, it returns a list with a single value: True
    def not_function(self, arguments: list, context: ExecutionContext) -> list[list]:

        combined = arguments[0]

        if context.solver.find_first(combined) is None:
            return [[None]]

        return []

    # ('not_empty', [element, ...])
    def not_empty(self, arguments: list, context: ExecutionContext) -> list[list]:

        elements = arguments[0]

        if not isinstance(elements, list):
            raise Exception(f"'not_empty' expects a list; given: {elements}")

        return [[None]] if len(elements) > 0 else []

    # ('let', E1, 5)
    def let(self, arguments: list, context: ExecutionContext) -> list[list]:

        return [[arguments[1], arguments[1]]]

    # ('det_equals', Var, [range-atoms], [body-atoms], E2)
    def determiner_equals(self, arguments: list, context: ExecutionContext) -> list[list]:

        quant_var, combined, number = arguments

        count = self.count_entities(quant_var, combined, context)

        if count == number:
            return [[None, None, None]]
        else:
            return []

    # ('det_greater_than', Var, [range-atoms], [body-atoms], E2)
    def determiner_greater_than(self, arguments: list, context: ExecutionContext) -> list[list]:

        quant_var, combined, number = arguments

        count = self.count_entities(quant_var, combined, context)

        if count > number:
            return [[None, None, None]]
        else:
            return []

    # ('det_less_than', Var, [range-atoms], [body-atoms], Number)
    def determiner_less_than(self, arguments: list, context: ExecutionContext) -> list[list]:

        quant_var, combined, number = arguments

        count = self.count_entities(quant_var, combined, context)

        if count < number:
            return [[None, None, None]]
        else:
            return []

    # counts the different values of the variable, because an entity can have several results
    def count_entities(self, variable: Variable, atoms: list[Atom], context: ExecutionContext) -> int:
        return len(OrderedSet([binding[variable.name] for binding in context.solver.solve(atoms)]))

    # ('det_all', Var, [range-atoms], [body-atoms])
    def determiner_all(self, arguments: list, context: ExecutionContext) -> list[list]:

        quant_var = arguments[0]
        range = arguments[1]
        body = arguments[2]

        entities = OrderedSet([binding[quant_var.name] for binding in context.solver.solve(range)])

        range_count = len(entities)
        results = OrderedSet()
        for entity in entities:
            bindings = context.solver.solve(bind_variables(body, {quant_var.name: entity}))
            if len(bindings) > 0:
                results.add(entity)

        result_count = len(results)

        success = result_count == range_count

        if success:
            return [[result, None, None] for result in results]
        else:
            return []

    # ('det_none', Var, [range-atoms], [body-atoms])
    def determiner_none(self, arguments: list, context: ExecutionContext) -> list[list]:

        quant_var, combined = arguments

        results = context.solver.solve(combined)
        count = len(results)

        if count == 0:
            return [[None, None]]
        else:
            return []

    # ('exec', [body-atoms], [body-atoms], ...)
    # executes body atoms and returns the binding
    def exec(self, arguments: list, context: ExecutionContext) -> BindingResult | list[list]:
        body = []
        for argument in arguments:
            body.extend(argument)

        results = context.solver.solve(body)
        count = len(results)

        if count == 0:
            result = []
        else:
            result = BindingResult(results)

        return result

    # ('and', [body-atoms], [body-atoms], ...)
    # executes body atoms and returns the binding
    def and_func(self, arguments: list, context: ExecutionContext) -> BindingResult | list[list]:
        body = []
        for argument in arguments:
            body.extend(argument)

        results = context.solver.solve(body)
        count = len(results)

        if count == 0:
            result = []
        else:
            result = BindingResult(results)

        return result

    # ('scope', [body-atoms], [body-atoms], ...)
    # checks if the body atoms have a result, but returns no bindings
    def scope(self, arguments: list, context: ExecutionContext) -> BindingResult | list[list]:

        body = []
        for argument in arguments:
            body.extend(argument)

        if context.solver.find_first(body) is None:
            return []

        return [[None] * len(arguments)]

    # ('reify', variable-atoms, constant-atoms)
    def reify(self, arguments: list, context: ExecutionContext) -> list[list]:

        atoms = arguments[0]

        if not isinstance(atoms, list):
            raise Exception(f"'store' expects a list of atoms; given: {atoms}")

        variable_map = {}
        reified_atoms = reify(atoms)

        return [[None, reified_atoms]]

    # ('store', [body-atoms])
    def store(self, arguments: list, context: ExecutionContext) -> list[list]:

        for atom in self.get_facts("store", arguments[0]):
            relations = self.find_relations(atom, context)

            # in a situation, the fact is only imagined: the modules don't store it
            if context.solver.situation is not None:
                context.solver.situation.add(atom)
                continue

            for relation in relations:
                if relation.write_function is not None:
                    relation_context = ExecutionContext(relation, context.solver, context.model, context.logger)
                    relation.write_function(flatten(atom), relation_context)

        return [[None]]

    # ('remove', [body-atoms])
    def remove(self, arguments: list, context: ExecutionContext) -> list[list]:

        for atom in self.get_facts("remove", arguments[0]):
            relations = self.find_relations(atom, context)

            # in a situation, the fact is only left out: the modules keep it
            if context.solver.situation is not None:
                context.solver.situation.remove(atom)
                continue

            is_removed = False
            for relation in relations:
                if relation.remove_function is not None:
                    relation_context = ExecutionContext(relation, context.solver, context.model, context.logger)
                    relation.remove_function(flatten(atom), relation_context)
                    is_removed = True

            if not is_removed:
                raise Exception(f"No relation called '{atom.predicate}' that can remove facts, available in the model")

        return [[None]]

    # the atoms that `store` and `remove` can handle
    def get_facts(self, predicate: str, atoms: any) -> list[Atom]:

        if not isinstance(atoms, list):
            raise Exception(f"'{predicate}' expects a list of atoms; given: {atoms}")

        for atom in atoms:
            if not isinstance(atom, Atom):
                raise Exception(f"'{predicate}' expects a list of atoms, and this is not an atom: {atom}")
            if len(get_variables(atom)) > 0:
                raise Exception(f"'{predicate}' can't handle a fact with a variable: {atom}")

        return atoms

    def find_relations(self, atom: Atom, context: ExecutionContext) -> list[Relation]:

        relations = context.model.find_relations(atom.predicate)
        if len(relations) == 0:
            raise Exception(f"No relation called '{atom.predicate}' available in the model")

        return relations

    # ('suppose', [action-atoms], [query-atoms])
    # The results of the query, in an imagined situation in which the actions have been performed
    def suppose(self, arguments: list, context: ExecutionContext) -> BindingResult:

        actions, query = arguments

        # a situation can be imagined within another one
        situation = Situation() if context.solver.situation is None else context.solver.situation.copy()
        solver = Solver(context.model, context.logger, situation, context.solver.premises)
        for action in actions:
            # if it's not known what an action does, its consequences are not known either
            if len(solver.solve([action])) == 0:
                return BindingResult([])
        return BindingResult(solver.solve(query))

    # ('$unification', term1, term2)
    # for example: ('$unification', [('just_left_of, 'sofa', 'table')], [('just_left_of', E1, E2)]
    def unification(self, arguments: list, context: ExecutionContext) -> BindingResult:

        term1 = arguments[0]
        term2 = arguments[1]
        binding = unification(term1, term2, {}, self.same_as_handler)
        return BindingResult([] if binding is None else [binding])

    # ('find_all', variable-name, body-atoms, result-variable)
    # ('find_all', [variable-name, variable-name...], body-atoms, result-variable)
    # Creates a list of all values of variable found by running body-atoms
    # There can be a list of variables, in which case a list of combinations is returned
    # Returned value is placed in result-variable
    def find_all(self, arguments: list, context: ExecutionContext) -> list[list]:

        variable = arguments[0]

        body = arguments[1]
        is_list = isinstance(variable, list)

        result = []

        bindings = context.solver.solve(body)
        for binding in bindings:
            if is_list:
                item = []
                for v in variable:
                    if v.name in binding:
                        item.append(binding[v.name])
                    else:
                        item.append(None)
                # skip duplicates
                if not item in result:
                    result.append(item)
            else:
                # skip duplicates
                if variable.name in binding:
                    item = binding[variable.name]
                    if not item in result:
                        result.append(item)

        return [[None, None, result]]

    # ('find_one', variable-name, body-atoms, result-variable)
    # ('fine_one', [variable-name, variable-name...], body-atoms, result-variable)
    # Returns only the first value (values) of the results.
    # Useful if you know there's only one result and you're don't want a list
    # There can be a list of variables, in which case a list of combinations is returned
    # Returned value is placed in result-variable
    def find_one(self, arguments: list, context: ExecutionContext) -> list[list]:

        results = self.find_all(arguments, context)
        if len(results[0][2]) == 0:
            return []
        else:
            return [[None, None, results[0][2][0]]]

    # ('create_query', body-atoms, result-variable)
    # Turns body atoms in a form, ready for the Solver
    def create_query(self, arguments: list, context: ExecutionContext) -> list[list]:
        body = arguments[0]

        result = make_query(body)

        return [[None, result]]

    # ('create_records', body-atoms, result-variable)
    # Turns body atoms in a form, ready to be stored
    def create_records(self, arguments: list, context: ExecutionContext) -> list[list]:
        body = arguments[0]

        result = create_records(body)

        return [[None, result]]

    # ('print', term)
    # print `term` to stdout
    def print(self, arguments: list, context: ExecutionContext) -> list[list]:
        term = arguments[0]

        print(term)

        return [[None]]

    # ('log', term, ...)
    # writes `term` to the logger
    def log(self, arguments: list, context: ExecutionContext) -> list[list]:

        name, value = arguments

        context.logger.add_value(name, value)

        return [[None] * len(arguments)]
