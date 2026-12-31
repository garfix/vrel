from vrel.entity.Atom import Atom
from vrel.entity.Id import Id
from vrel.entity.Variable import Variable
from vrel.processor.semantic_composer.helper.VariableGenerator import VariableGenerator

# the type of an id that is made from a variable
REIFIED_TYPE = "entity"


def name_anonymous_variables(term: any, variable_generator: VariableGenerator):
    """
    Gives each `_` a name of its own
    """
    if isinstance(term, list):
        return [name_anonymous_variables(arg, variable_generator) for arg in term]
    elif isinstance(term, Atom):
        return term.apply_to_each_atom(lambda arg: name_anonymous_variables(arg, variable_generator))
    elif isinstance(term, Variable) and term.is_anonymous():
        return Variable(variable_generator.next())
    else:
        return term


def generate_variables(term: any, variable_generator: VariableGenerator, variable_map: dict):
    # list
    if isinstance(term, list):
        return [generate_variables(arg, variable_generator, variable_map) for arg in term]
    # atom
    elif isinstance(term, Atom):
        return term.apply_to_each_atom(lambda arg: generate_variables(arg, variable_generator, variable_map))
    # variable
    elif isinstance(term, Variable):
        if term.is_anonymous():
            return Variable(variable_generator.next())
        elif term.name in variable_map:
            return variable_map[term.name]
        else:
            v = Variable(variable_generator.next())
            variable_map[term.name] = v
            return v
    else:
        # just the value
        return term


def generate_constants(term: any, variable_generator: VariableGenerator, variable_map: dict):
    # list
    if isinstance(term, list):
        return [generate_constants(arg, variable_generator, variable_map) for arg in term]
    # atom
    elif isinstance(term, Atom):
        return term.apply_to_each_atom(lambda arg: generate_constants(arg, variable_generator, variable_map))
    # variable
    elif isinstance(term, Variable):
        if term.is_anonymous():
            return Id(variable_generator.next(), REIFIED_TYPE)
        elif term.name in variable_map:
            return variable_map[term.name]
        else:
            v = Id(variable_generator.next(), REIFIED_TYPE)
            variable_map[term.name] = v
            return v
    else:
        # just the value
        return term


def reify(term: any):
    # list
    if isinstance(term, list):
        return [reify(arg) for arg in term]
    # atom
    elif isinstance(term, Atom):
        return term.apply_to_each_atom(lambda arg: reify(arg))
    # variable
    elif isinstance(term, Variable):
        return reify_variable(term)
    else:
        # just the value
        return term


def reify_variable(variable: Variable):
    return Id(variable.name, REIFIED_TYPE)


def variablize(term):
    # list
    if isinstance(term, list):
        return [variablize(arg) for arg in term]
    # atom
    elif isinstance(term, Atom):
        a = term.copy()
        a.arguments = variablize(a.arguments)
        a.modifiers = variablize(a.modifiers)
        return a
    # variable
    elif isinstance(term, str) and term[0:3] == "DLG":
        return Variable(term)
    # id
    elif isinstance(term, Id):
        return Variable(term.id)
    else:
        # just the value
        return term


def ids_to_variables(term: any, ids: dict):
    """
    Replaces each id by a variable, so that it can stand for any entity
    ids: is filled with the id for each variable name
    """
    if isinstance(term, list):
        return [ids_to_variables(arg, ids) for arg in term]
    elif isinstance(term, Atom):
        return term.apply_to_each_atom(lambda arg: ids_to_variables(arg, ids))
    elif isinstance(term, Id):
        name = f"{term.type}:{term.id}"
        ids[name] = term
        return Variable(name)
    else:
        return term
