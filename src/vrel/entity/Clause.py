from vrel.entity.Id import Id


class Clause:
    """
    The participants of a clause: the entities that have a syntactic function in it.
    An entity with two functions is listed twice.
    """

    participants: list[Id]

    def __init__(self):
        self.participants = []

    def add_participant(self, id: Id):
        self.participants.append(id)

    def get_other_participants(self, ids: list[Id]) -> list[Id]:
        """
        Returns all participants, except for a single occurrence of the participant that is known by `ids`
        """
        others = []
        found = False
        for participant in self.participants:
            if participant in ids and not found:
                found = True
            else:
                others.append(participant)
        return others
