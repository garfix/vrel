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

score = {SYN_FUNCTION_SUBJECT: 3, SYN_FUNCTION_OBJECT: 2, SYN_FUNCTION_INDIRECT_OBJECT: 1, SYN_FUNCTION_PRED: 0}


class AnaphoraResolver:

    def resolve_anaphora(
        self,
        atoms: list[Atom],
        root: ParseTreeNode,
        name_ids: dict[str, Id],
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
        self.resolve_parse_tree_node(root, name_ids, dialog_context, logger, solver, functions, model)

    def resolve_parse_tree_node(
        self,
        node: ParseTreeNode,
        name_ids: dict[str, Id],
        dialog_context: DialogContext,
        logger: SomeLogger,
        solver: SomeSolver,
        functions: dict[str, str],
        model: SomeModel,
    ):
        # print(node.category, functions)

        # implied functions apply only within this node, and are not a mention of the entity
        implied_syntactic_functions = node.rule.antecedent.implied_syntactic_functions
        if implied_syntactic_functions:
            functions = functions | {
                function: self.get_entity_id(variable, name_ids)
                for function, variable in implied_syntactic_functions.items()
            }

        for i, child in enumerate(node.children):
            consequent = node.rule.consequents[i]
            function = consequent.syntactic_function
            if function:
                function_id = None
                if len(consequent.arguments) > 0:
                    function_id = self.get_entity_id(consequent.arguments[0], name_ids)
                    print("FUNCTION", function, function_id)
                    # may overwrite higher up function
                    functions[function] = function_id
                    dialog_context.update_saliency(function_id, score[function])

            reference = child.rule.ref
            if reference:
                self.handle_reference(reference, function, functions, dialog_context, logger, solver, model)
            self.resolve_parse_tree_node(child, name_ids, dialog_context, logger, solver, functions, model)

    def get_entity_id(self, variable: str, name_ids: dict[str, Id]) -> Id:
        # a named entity already has an id
        id = name_ids.get(variable)
        return id if id is not None else reify_variable(Variable(variable))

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
    ) -> bool:
        """
        A pronoun can be used for an entity only if the reader would resolve it to that same entity.
        """
        referent = dialog_context.find_matching_entity(
            features,
            variable,
            solver,
            dialog_context.output_syntactic_function,
            dialog_context.output_syntactic_functions,
        )

        return referent is not None and id in referent.ids
