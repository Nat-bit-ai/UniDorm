"""Custom dynamic array implementation."""

from typing import Any


class DynamicArray:
    """Resizable array backed by a fixed-size storage block."""

    def __init__(self, capacity: int = 8) -> None:
        """Initialize an empty dynamic array with the given initial capacity."""
        pass

    def append(self, item: Any) -> None:
        """Add an item to the end of the array."""
        pass

    def get(self, index: int) -> Any:
        """Return the item at the given index."""
        pass

    def insert(self, index: int, item: Any) -> None:
        """Insert an item at the given index, shifting subsequent items right."""
        pass

    def remove(self, index: int) -> Any:
        """Remove and return the item at the given index."""
        pass

    def size(self) -> int:
        """Return the number of items currently stored in the array."""
        pass

    def is_empty(self) -> bool:
        """Return True if the array contains no items."""
        pass
