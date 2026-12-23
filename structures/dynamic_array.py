"""Custom dynamic array implementation backed by a raw capacity block."""


class DynamicArray:
    """Resizable sequence using a pre-allocated slot array without built-in lists."""

    def __init__(self, initial_capacity: int = 4) -> None:
        if initial_capacity < 1:
            raise ValueError("Initial capacity must be at least 1.")
        self._capacity: int = initial_capacity
        self._count: int = 0
        self._slots = [None] * self._capacity

    def _resize(self, new_capacity: int) -> None:
        """Reallocate internal storage to new_capacity and copy existing items."""
        new_slots = [None] * new_capacity
        idx = 0
        while idx < self._count:
            new_slots[idx] = self._slots[idx]
            idx += 1
        self._slots = new_slots
        self._capacity = new_capacity

    def size(self) -> int:
        """Return the number of stored elements."""
        return self._count

    def is_empty(self) -> bool:
        """Return True if the array contains no elements."""
        return self._count == 0

    def get(self, index: int) -> object:
        """Return the element at index or raise IndexError if out of range."""
        if index < 0 or index >= self._count:
            raise IndexError("Index out of range.")
        return self._slots[index]

    def append(self, item: object) -> None:
        """Append item to the end of the array, resizing if full."""
        if self._count == self._capacity:
            self._resize(self._capacity * 2)
        self._slots[self._count] = item
        self._count += 1

    def insert(self, index: int, item: object) -> None:
        """Insert item at index (0 <= index <= size), shifting elements right."""
        if index < 0 or index > self._count:
            raise IndexError("Index out of range.")
        if self._count == self._capacity:
            self._resize(self._capacity * 2)

        pos = self._count
        while pos > index:
            self._slots[pos] = self._slots[pos - 1]
            pos -= 1

        self._slots[index] = item
        self._count += 1

    def remove(self, index: int) -> object:
        """Remove and return the element at index, shifting elements left."""
        if index < 0 or index >= self._count:
            raise IndexError("Index out of range.")

        removed_item = self._slots[index]
        pos = index
        while pos < self._count - 1:
            self._slots[pos] = self._slots[pos + 1]
            pos += 1

        self._slots[self._count - 1] = None
        self._count -= 1
        return removed_item
