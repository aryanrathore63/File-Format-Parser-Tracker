from __future__ import annotations

from typing import Any, Dict, Generic, Iterable, Iterator, List, TypeVar

T = TypeVar("T")


class ReorderBuffer(Generic[T]):
    def __init__(self) -> None:
        self._buffer: Dict[int, T] = {}
        self._next_index = 0

    def add(self, index: int, value: T) -> None:
        self._buffer[index] = value

    def drain(self) -> Iterator[T]:
        while self._next_index in self._buffer:
            yield self._buffer.pop(self._next_index)
            self._next_index += 1

    def items(self) -> List[T]:
        return [self._buffer[index] for index in sorted(self._buffer)]
