"""Custom circular queue implementation."""

from typing import Any


class CircularQueue:
    """Fixed-capacity FIFO queue backed by a circular array."""

    def __init__(self, capacity: int = 16) -> None:
        """Initialize an empty circular queue with the given capacity."""
        self.capacity = capacity
        self.queue = [None] * capacity
        self.front = 0
        self.rear = 0
        self.count = 0
        

    def enqueue(self, item: Any) -> None:
        """Add an item to the back of the queue."""
        if self.is_full():
            raise OverflowError("Queue is full")

        self.queue[self.rear] = item
        self.rear = (self.rear + 1) % self.capacity
        self.count += 1

    def dequeue(self) -> Any:
        """Remove and return the item at the front of the queue."""
        if self.is_empty():
            raise IndexError("Queue is empty")

        item = self.queue[self.front]
        self.queue[self.front] = None
        self.front = (self.front + 1) % self.capacity
        self.count -= 1

        return item

    def peek(self) -> Any:
        """Return the item at the front of the queue without removing it."""
        if self.is_empty():
            raise IndexError("Queue is empty")

        return self.queue[self.front]

    def size(self) -> int:
        """Return the number of items currently in the queue."""
        return self.count

    def is_empty(self) -> bool:
        """Return True if the queue contains no items."""
        return self.count == 0

    def is_full(self) -> bool:
        """Return True if the queue has reached its capacity."""
        return self.count == self.capacity
