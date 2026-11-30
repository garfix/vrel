from vrel.entity.Atom import Atom
from vrel.entity.BasicReference import BasicReference
from vrel.entity.Variable import Variable


class Reference(BasicReference):

    variable: Variable
    features: list[Atom]

    def __init__(self, id, variable, features: list):
        super().__init__(id)
        self.variable = variable
        self.features = features

    def __repr__(self):
        return f"Reference({self.id} | {self.variable} | {self.features})"
