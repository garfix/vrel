import typing as t

T = t.TypeVar("T")


# From: https://github.com/bustawin/ordered-set-37/tree/master
class OrderedSet(t.MutableSet[T]):
    """
    A set that preserves insertion order.
    The dict tells quickly if an element is present, the list gives quick access by index.
    """
    
    __slots__ = ('_d', '_list')

    def __init__(self, iterable: t.Optional[t.Iterable[T]] = None):
        self._d = dict.fromkeys(iterable) if iterable else {}
        self._list = list(self._d)

    def add(self, x: T) -> None:
        if x not in self._d:
            self._d[x] = None
            self._list.append(x)

    def clear(self) -> None:
        self._d.clear()
        self._list.clear()

    def discard(self, x: T) -> None:
        if x in self._d:
            del self._d[x]
            self._list.remove(x)

    def __getitem__(self, index) -> T:
        return self._list[index]

    def __contains__(self, x: object) -> bool:
        return self._d.__contains__(x)

    def __len__(self) -> int:
        return self._d.__len__()

    def __iter__(self) -> t.Iterator[T]:
        return self._list.__iter__()

    def __str__(self):
        return f"{{{', '.join(str(i) for i in self)}}}"

    def __repr__(self):
        return f"<OrderedSet {self}>"