from __future__ import annotations
import copy
from vrel.entity.BasicReference import BasicReference


class Reference(BasicReference):
    """
    The phrase refers to a known entity. The meaning of the phrase describes that entity.
    """

    # a pronoun only refers to an entity that was mentioned recently
    pronoun: bool
    # must the referent be another participant in the clause? (himself, herself)
    reflexive: bool

    def __init__(self, id, pronoun: bool = False, reflexive: bool = False):
        super().__init__(id)
        self.pronoun = pronoun
        self.reflexive = reflexive

    def copy(self) -> Reference:
        return copy.copy(self)

    def with_id(self, id) -> Reference:
        r = self.copy()
        r.id = id
        return r

    def __repr__(self):
        return f"Reference({self.id} | {self.pronoun} | {self.reflexive})"
