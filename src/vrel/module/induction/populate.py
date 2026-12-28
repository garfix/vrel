from vrel.entity.Atom import Atom
from vrel.module.PlainReadWriteModule import PlainReadWriteModule


def populate(event_memory: PlainReadWriteModule, atoms: list[Atom]):
    """
    Replaces the contents of the event memory by these atoms
    """
    event_memory.clear()
    for atom in atoms:
        event_memory.add_atom(atom)
