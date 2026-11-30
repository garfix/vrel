from vrel.entity.Id import Id


class BasicReference:
    id: Id

    def __init__(self, id: Id):
        self.id = id
