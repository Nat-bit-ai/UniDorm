"""Custom binary max-heap for UniDorm student priority ordering."""

from typing import Any, Optional

from records.models import has_higher_priority


class MaxHeap:
    """Store items in priority order using a custom binary max-heap."""

    def __init__(self, initial_capacity: int = 4) -> None:
        """Create an empty heap with a fixed-size backing array."""
        if initial_capacity < 1:
            raise ValueError("initial_capacity must be at least 1")
        self._items: list[Optional[Any]] = [None] * initial_capacity
        self._size = 0

    def push(self, item: Any) -> None:
        """Insert an item while preserving heap priority order."""
        if self._size == len(self._items):
            self._resize()
        self._items[self._size] = item
        self._size += 1
        self._sift_up(self._size - 1)

    def pop(self) -> Any:
        """Remove and return the highest-priority item."""
        if self.is_empty():
            raise IndexError("pop from empty heap")
        highest = self._items[0]
        last_item = self._items[self._size - 1]
        self._items[self._size - 1] = None
        self._size -= 1
        if self._size > 0:
            self._items[0] = last_item
            self._sift_down(0)
        return highest

    def peek(self) -> Any:
        """Return the highest-priority item without removing it."""
        if self.is_empty():
            raise IndexError("peek from empty heap")
        return self._items[0]

    def size(self) -> int:
        """Return the number of items stored."""
        return self._size

    def is_empty(self) -> bool:
        """Return True when the heap contains no items."""
        return self._size == 0

    def _resize(self) -> None:
        """Double the backing-array capacity."""
        new_items: list[Optional[Any]] = [None] * (len(self._items) * 2)
        for index in range(self._size):
            new_items[index] = self._items[index]
        self._items = new_items

    def _sift_up(self, child_index: int) -> None:
        """Restore heap order toward the root."""
        while child_index > 0:
            parent_index = (child_index - 1) // 2
            child = self._items[child_index]
            parent = self._items[parent_index]
            if child is None or parent is None:
                return
            if not has_higher_priority(child, parent):
                return
            self._items[parent_index], self._items[child_index] = child, parent
            child_index = parent_index

    def _sift_down(self, parent_index: int) -> None:
        """Restore heap order toward the leaves."""
        while True:
            left_index = 2 * parent_index + 1
            right_index = 2 * parent_index + 2
            highest_index = parent_index

            if left_index < self._size:
                left_item = self._items[left_index]
                highest_item = self._items[highest_index]
                if (left_item is not None and highest_item is not None
                        and has_higher_priority(left_item, highest_item)):
                    highest_index = left_index

            if right_index < self._size:
                right_item = self._items[right_index]
                highest_item = self._items[highest_index]
                if (right_item is not None and highest_item is not None
                        and has_higher_priority(right_item, highest_item)):
                    highest_index = right_index

            if highest_index == parent_index:
                return
            self._items[parent_index], self._items[highest_index] = (
                self._items[highest_index], self._items[parent_index]
            )
            parent_index = highest_index
