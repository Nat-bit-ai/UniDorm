"""Custom circular queue implementation."""

from typing import Any


class CircularQueue:
    """Fixed-capacity FIFO queue backed by a circular array."""

    def __init__(self, capacity: int = 16) -> None:
        """Initialize an empty circular queue with the given capacity."""
        pass

    def enqueue(self, item: Any) -> None:
        """Add an item to the back of the queue."""
        pass

    def dequeue(self) -> Any:
        """Remove and return the item at the front of the queue."""
        pass

    def peek(self) -> Any:
        """Return the item at the front of the queue without removing it."""
        pass

    def size(self) -> int:
        """Return the number of items currently in the queue."""
        pass

    def is_empty(self) -> bool:
        """Return True if the queue contains no items."""
        pass

    def is_full(self) -> bool:
        """Return True if the queue has reached its capacity."""
        pass
