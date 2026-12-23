"""Custom max-heap priority queue implementation."""

from typing import Any

from records.models import has_higher_priority


class MaxHeap:
    """Binary max-heap ordered by student priority rules."""

    def __init__(self, initial_capacity: int = 4) -> None:
        """Initialize an empty max-heap with a fixed-size backing block."""
        if initial_capacity < 1:
            raise ValueError("initial_capacity must be at least 1")
        self._capacity: int = initial_capacity
        self._items = [None] * self._capacity
        self._size: int = 0

    def push(self, item: Any) -> None:
        """Insert an item into the heap and restore the heap property."""
        if item is None:
            raise ValueError("item cannot be None")
        if self._size == self._capacity:
            self._resize()
        self._items[self._size] = item
        self._size += 1
        self._sift_up(self._size - 1)

    def pop(self) -> Any:
        """Remove and return the highest-priority item from the heap."""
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
        """Return the number of items currently in the heap."""
        return self._size

    def is_empty(self) -> bool:
        """Return True if the heap contains no items."""
        return self._size == 0

    def _resize(self) -> None:
        """Double the backing-array capacity."""
        new_capacity = self._capacity * 2
        new_items = [None] * new_capacity
        for index in range(self._size):
            new_items[index] = self._items[index]
        self._items = new_items
        self._capacity = new_capacity

    def _sift_up(self, child_index: int) -> None:
        """Restore heap order toward the root."""
        while child_index > 0:
            parent_index = (child_index - 1) // 2
            child = self._items[child_index]
            parent = self._items[parent_index]
            if not has_higher_priority(child, parent):
                return
            self._items[parent_index] = child
            self._items[child_index] = parent
            child_index = parent_index

    def _sift_down(self, parent_index: int) -> None:
        """Restore heap order toward the leaves."""
        while True:
            left_index = 2 * parent_index + 1
            right_index = 2 * parent_index + 2
            highest_index = parent_index

            if (
                left_index < self._size
                and has_higher_priority(
                    self._items[left_index], self._items[highest_index]
                )
            ):
                highest_index = left_index

            if (
                right_index < self._size
                and has_higher_priority(
                    self._items[right_index], self._items[highest_index]
                )
            ):
                highest_index = right_index

            if highest_index == parent_index:
                return
            temp = self._items[parent_index]
            self._items[parent_index] = self._items[highest_index]
            self._items[highest_index] = temp
            parent_index = highest_index
