"""Custom singly linked list implementation for issued items."""

from typing import Any, Optional


class IssuedItem:
    """Record representing an item issued to a student."""

    def __init__(
        self,
        item_id: int,
        student_id: int,
        item_name: str
    ) -> None:
        """Initialize an issued item record."""
        self.item_id = item_id
        self.student_id = student_id
        self.item_name = item_name
        self.returned = False


class Node:
    """Node containing an issued item record."""

    def __init__(self, item: IssuedItem) -> None:
        """Initialize a node with an issued item."""
        self.item = item
        self.next: Optional["Node"] = None


class LinkedList:
    """Singly linked list for tracking issued dormitory items."""

    def __init__(self) -> None:
        """Initialize an empty linked list."""
        self.head: Optional[Node] = None
        self.tail: Optional[Node] = None
        self._size = 0

    def add(self, item: IssuedItem) -> None:
        """Add an issued item record to the linked list."""
        if self.find(item.item_id) is not None:
            raise ValueError("Item ID already exists.")

        new_node = Node(item)

        if self.head is None:
            self.head = new_node
            self.tail = new_node
        else:
            self.tail.next = new_node
            self.tail = new_node

        self._size += 1

    def remove(self, item_id: int) -> Optional[IssuedItem]:
        """Remove an item by ID and return its record."""
        if self.head is None:
            return None

        # Handle deletion of the head node
        if self.head.item.item_id == item_id:
            removed_item = self.head.item
            self.head = self.head.next
            self._size -= 1

            if self.head is None:
                self.tail = None

            return removed_item

        previous = self.head
        current = self.head.next

        while current is not None:
            if current.item.item_id == item_id:
                removed_item = current.item
                previous.next = current.next

                # Handle deletion of the tail node
                if current == self.tail:
                    self.tail = previous

                self._size -= 1
                return removed_item

            previous = current
            current = current.next

        return None

    def find(self, item_id: int) -> Optional[IssuedItem]:
        """Search for an issued item by ID."""
        current = self.head

        while current is not None:
            if current.item.item_id == item_id:
                return current.item

            current = current.next

        return None

    def return_item(self, item_id: int) -> bool:
        """Mark an issued item as returned."""
        item = self.find(item_id)

        if item is None:
            return False

        if item.returned:
            return False

        item.returned = True
        return True

    def size(self) -> int:
        """Return the number of nodes in the linked list."""
        return self._size

    def is_empty(self) -> bool:
        """Return True if the linked list contains no nodes."""
        return self.head is None
