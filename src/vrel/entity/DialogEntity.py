from vrel.entity.Atom import Atom
from vrel.entity.Id import Id


class DialogEntity:
    ids: list[Id]
    saliency: int
    features: list[Atom]

    def __init__(self, ids: list[int], saliency: float, features: list[Atom]):
        self.ids = ids
        self.saliency = saliency
        self.features = features

    def __repr__(self):
        return f"DE ids: {self.ids} | sal: {self.saliency} | feat: {self.features}"
