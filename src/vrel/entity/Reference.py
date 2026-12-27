from vrel.entity.Atom import Atom
from vrel.entity.BasicReference import BasicReference
from vrel.entity.Variable import Variable


class Reference(BasicReference):

    variable: Variable
    features: list[Atom]
    # must the referent be another participant in the clause? (himself, herself)
    reflexive: bool

    def __init__(self, id, variable, features: list, reflexive: bool = False):
        super().__init__(id)
        self.variable = variable
        self.features = features
        self.reflexive = reflexive

    def __repr__(self):
        return f"Reference({self.id} | {self.variable} | {self.features} | {self.reflexive})"
