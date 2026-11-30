from vrel.core.constants import FEATURE, SAME_AS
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

        dialog_context.process_atoms(atoms, model)

        functions: dict[str, str] = {}
        self.resolve_parse_tree_node(root, dialog_context, logger, solver, functions)

    def resolve_parse_tree_node(
        self,
        node: ParseTreeNode,
        dialog_context: DialogContext,
        logger: SomeLogger,
        solver: SomeSolver,
        functions: dict[str, str],
    ):

        for i, child in enumerate(node.children):
            function = node.rule.consequents[i].function
            reference = child.rule.ref
            if reference:
                self.handle_reference(reference, dialog_context, logger, solver)
            self.resolve_parse_tree_node(child, dialog_context, logger, solver, functions)

    def handle_reference(
        self,
        reference: BasicReference,
        dialog_context: DialogContext,
        logger: SomeLogger,
        solver: SomeSolver,
    ):
        if isinstance(reference, Reference):
            id = reify_variable(reference.id)
            variable = reference.variable
            features = reference.features

            referent = dialog_context.find_matching_entity(features, variable, solver)

            if referent:
                logger.add_value("id", id)
                logger.add_value("features", features)
                logger.add_value("entities", dialog_context.entities)
                logger.add_value("referent", referent.ids)

                print(f"SAME AS REFERENCE {id}, {referent.ids[0]}")
                solver.write_atom(Atom(SAME_AS, id, referent.ids[0]))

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

        salient_entities = dialog_context.get_salient_entities(variable, features, solver)

        # entity does not match features: don't use its pronoun
        found = False
        for salient_entity in salient_entities:
            if id in salient_entity.ids:
                found = True
        if not found:
            print("3 entity doesn't match")
            return False

        # the pronoun would be ambiguous: don't use the pronoun
        if len(salient_entities) > 1:
            print("ambiguous")
            return False

        print("pronoun ok!")

        return True
