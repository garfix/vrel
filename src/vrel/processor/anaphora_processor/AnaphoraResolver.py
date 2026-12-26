import copy

from vrel.core.constants import (
    FEATURE,
    SAME_AS,
    SYN_FUNCTION_INDIRECT_OBJECT,
    SYN_FUNCTION_OBJECT,
    SYN_FUNCTION_PRED,
    SYN_FUNCTION_SUBJECT,
)
from vrel.core.functions.variables import reify_variable
from vrel.entity.Atom import Atom
from vrel.entity.BasicReference import BasicReference
from vrel.entity.DialogContext import DialogContext
from vrel.entity.Id import Id
from vrel.entity.ParseTreeNode import ParseTreeNode
from vrel.entity.Reference import Reference
from vrel.entity.Variable import Variable
from vrel.interface.SomeLogger import SomeLogger
from vrel.interface.SomeModel import SomeModel
from vrel.interface.SomeSolver import SomeSolver

THRESHOLD = 0.125

score = {SYN_FUNCTION_SUBJECT: 3, SYN_FUNCTION_OBJECT: 2, SYN_FUNCTION_INDIRECT_OBJECT: 1, SYN_FUNCTION_PRED: 0}


class AnaphoraResolver:

    def resolve_anaphora(
        self,
        atoms: list[Atom],
        root: ParseTreeNode,
        dialog_context: DialogContext,
        model: SomeModel,
        solver: SomeSolver,
        logger: SomeLogger,
    ):
        same_as_relations = model.find_relations(SAME_AS)
        if len(same_as_relations) == 0:
            return

        dialog_context.consolidate_entities(model)

        dialog_context.decay_saliency()

        # dialog_context.process_atoms(atoms, model)

        print("TREE")

        functions: dict[str, str] = {}
        self.resolve_parse_tree_node(root, dialog_context, logger, solver, functions, model)

    def resolve_parse_tree_node(
        self,
        node: ParseTreeNode,
        dialog_context: DialogContext,
        logger: SomeLogger,
        solver: SomeSolver,
        functions: dict[str, str],
        model: SomeModel,
    ):
        # print(node.category, functions)
        for i, child in enumerate(node.children):
            function = node.rule.consequents[i].function
            if function:
                function_id = None
                if len(node.rule.consequents[i].arguments) > 0:
                    variable = node.rule.consequents[i].arguments[0]
                    function_id = reify_variable(Variable(variable))
                    print("FUNCTION", function, function_id)
                    # may overwrite higher up function
                    functions[function] = function_id
                    dialog_context.update_saliency(function_id, score[function])

            reference = child.rule.ref
            if reference:
                self.handle_reference(reference, function, functions, dialog_context, logger, solver, model)
            self.resolve_parse_tree_node(child, dialog_context, logger, solver, functions, model)

    def handle_reference(
        self,
        reference: BasicReference,
        function: str | None,
        functions: dict[str, str],
        dialog_context: DialogContext,
        logger: SomeLogger,
        solver: SomeSolver,
        model: SomeModel,
    ):
        if isinstance(reference, Reference):
            id = reify_variable(reference.id)
            variable = reference.variable
            features = reference.features

            print("")
            print(f"find a referent for {id}", "")

            referent = dialog_context.find_matching_entity(features, variable, solver, function, functions)

            if referent:
                print("features", copy.copy(features))
                print("function", function)
                print("functions", copy.copy(functions))
                print("entities", copy.copy(dialog_context.entities))
                print("referent", copy.copy(referent))

                print(f"SAME AS REFERENCE {id}, {referent.ids[0]}")
                solver.write_atom(Atom(SAME_AS, id, referent.ids[0]))
                dialog_context.consolidate_entities(model)
            else:
                print("No referent found")

    def check_pronoun(
        self, id: Id, variable: Variable, features: list[Atom], dialog_context: DialogContext, solver: SomeSolver
    ):
        print(f"check_pronoun: {id} {variable} {features} {dialog_context.entities}")

        index = dialog_context.find_index(id)
        if index == None:
            print("1 id does not exist")
            return False

        data = dialog_context.entities[index]

        # entity too old: don't use a pronoun
        saliency = data.saliency
        if saliency < THRESHOLD:
            print("2 not salient")
            return False

        salient_entities = dialog_context.get_salient_entities(variable, features, solver, None, {})

        # entity does not match features: don't use its pronoun
        found = False
        for salient_entity in salient_entities:
            if id in salient_entity.ids:
                found = True
        if not found:
            print("3 entity doesn't match")
            return False

        # another matching entity is at least as salient, so the pronoun would be ambiguous: don't use the pronoun
        for other in salient_entities:
            if id not in other.ids and other.saliency >= saliency:
                print("ambiguous")
                return False

        print("pronoun ok!")

        return True
