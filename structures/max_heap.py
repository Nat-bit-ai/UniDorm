"""Custom binary max-heap ordered by has_higher_priority."""

from typing import Any

from records.models import has_higher_priority

INITIAL_CAPACITY = 8


class MaxHeap:
    """Binary heap that always keeps the highest-priority item on top."""

    def __init__(self, capacity: int = INITIAL_CAPACITY) -> None:
        """Create an empty heap with room for `capacity` items."""
        if not isinstance(capacity, int) or capacity < 1:
            raise ValueError("capacity must be a positive whole number")
        self._data = [None] * capacity  # raw storage block
        self._size = 0

    def size(self) -> int:
        """Return the number of items in the heap."""
        return self._size

    def is_empty(self) -> bool:
        """Return True if the heap has no items."""
        return self._size == 0

    def peek(self) -> Any:
        """Return the highest-priority item without removing it."""
        if self.is_empty():
            raise IndexError("peek from empty heap")
        return self._data[0]

    def push(self, item: Any) -> None:
        """Add an item, growing the storage if it is full."""
        if item is None:
            raise ValueError("cannot push None")
        if self._size == len(self._data):
            self._resize(len(self._data) * 2)
        self._data[self._size] = item
        self._size += 1
        self._sift_up(self._size - 1)

    def pop(self) -> Any:
        """Remove and return the highest-priority item."""
        if self.is_empty():
            raise IndexError("pop from empty heap")
        top = self._data[0]
        self._size -= 1
        self._data[0] = self._data[self._size]
        self._data[self._size] = None
        if self._size > 0:
            self._sift_down(0)
        return top

    def _resize(self, new_capacity: int) -> None:
        """Copy items into a bigger storage block."""
        new_data = [None] * new_capacity
        for index in range(self._size):
            new_data[index] = self._data[index]
        self._data = new_data

    def _swap(self, first: int, second: int) -> None:
        """Swap two stored items."""
        self._data[first], self._data[second] = self._data[second], self._data[first]

    def _sift_up(self, index: int) -> None:
        """Move the item at `index` up while it beats its parent."""
        while index > 0:
            parent = (index - 1) // 2
            if has_higher_priority(self._data[index], self._data[parent]):
                self._swap(index, parent)
                index = parent
            else:
                break

    def _sift_down(self, index: int) -> None:
        """Move the item at `index` down until both children are weaker."""
        while True:
            left = 2 * index + 1
            right = left + 1
            best = index
            if left < self._size and has_higher_priority(
                self._data[left], self._data[best]
            ):
                best = left
            if right < self._size and has_higher_priority(
                self._data[right], self._data[best]
            ):
                best = right
            if best == index:
                break
            self._swap(index, best)
            index = best