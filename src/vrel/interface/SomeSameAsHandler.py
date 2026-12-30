from abc import abstractmethod

from vrel.entity.Id import Id


class SomeSameAsHandler:

    @abstractmethod
    def get_same_as_variants(self, bound_arguments: list) -> list[list]:
        pass

    def get_same_as(self, id: Id) -> list[int | str]:
        pass

    def same_as(self, id1: Id, id2: Id) -> bool:
        pass
