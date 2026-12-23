"""Custom singly linked list implementation."""

from typing import Any, Optional

from structures.dynamic_array import DynamicArray


class _Node:
    """Internal node storing an item and a reference to the next node."""

    def __init__(self, item: Any) -> None:
        """Initialize a node with an item."""
        self.item = item
        self.next_node: Optional["_Node"] = None


class LinkedList:
    """Singly linked list for tracking sequential items."""

    def __init__(self) -> None:
        """Initialize an empty linked list."""
        self._head: Optional[_Node] = None
        self._tail: Optional[_Node] = None
        self._size: int = 0

    def add(self, item: Any) -> None:
        """Add an item to the linked list."""
        new_node = _Node(item)

        if self._head is None:
            self._head = new_node
            self._tail = new_node
        else:
            assert self._tail is not None
            self._tail.next_node = new_node
            self._tail = new_node

        self._size += 1

    def remove(self, item: Any) -> Any:
        """Remove the matching item from the linked list."""
        if self._head is None:
            return None

        if self._head.item == item:
            removed_item = self._head.item
            self._head = self._head.next_node
            self._size -= 1

            if self._head is None:
                self._tail = None

            return removed_item

        previous = self._head
        current = self._head.next_node

        while current is not None:
            if current.item == item:
                removed_item = current.item
                previous.next_node = current.next_node

                if current is self._tail:
                    self._tail = previous

                self._size -= 1
                return removed_item

            previous = current
            current = current.next_node

        return None

    def find(self, item: Any) -> Any:
        """Search for and return the matching item, or None if not found."""
        current = self._head

        while current is not None:
            if current.item == item:
                return current.item
            current = current.next_node

        return None

    def size(self) -> int:
        """Return the number of nodes in the linked list."""
        return self._size

    def is_empty(self) -> bool:
        """Return True if the linked list contains no nodes."""
        return self._size == 0

    def to_dynamic_array(self) -> DynamicArray:
        """Return all items in list order inside a DynamicArray."""
        items = DynamicArray()
        current = self._head
        while current is not None:
            items.append(current.item)
            current = current.next_node
        return items
