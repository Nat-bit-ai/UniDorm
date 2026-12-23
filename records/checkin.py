"""Check-in, placement verification, and issued-items management."""

from typing import Any, Optional

from algorithms.allocation import AllocationResult
from structures.circular_queue import CircularQueue
from structures.dynamic_array import DynamicArray
from structures.hash_table import HashTable
from structures.linked_list import LinkedList

QUEUED = "queued"
CHECKED_IN = "checked_in"


class IssuedItem:
    """One item issued to a student."""

    def __init__(self, student_id: str, item_name: str, quantity: int) -> None:
        """Create an issued item; quantity must be a positive whole number."""
        if not isinstance(quantity, int) or quantity <= 0:
            raise ValueError("quantity must be a positive whole number")
        self.student_id = student_id
        self.item_name = item_name
        self.quantity = quantity

    def __eq__(self, other: object) -> bool:
        """Two items match when student and item name match."""
        return (
            isinstance(other, IssuedItem)
            and self.student_id == other.student_id
            and self.item_name == other.item_name
        )


class CheckInManager:
    """Manages student check-in queue, placement verification, and issued items."""

    def __init__(self, result: AllocationResult, rooms: DynamicArray) -> None:
        """Initialize the check-in manager from an AllocationResult and rooms."""
        if result is None or rooms is None:
            raise ValueError("result and rooms are required")
        self._result = result
        self._rooms = rooms
        # Only placed students can queue, so this capacity is never exceeded.
        self._queue = CircularQueue(max(1, result.assignments.size()))
        self._status = HashTable()  # student_id -> QUEUED or CHECKED_IN
        self._checked_in = DynamicArray()
        self._issued = LinkedList()

    def request_checkin(self, student_id: str) -> None:
        """Enqueue a student ID for check-in processing."""
        if self.verify_placement(student_id) is None:
            raise ValueError(f"{student_id} has no placement")
        if self._status.contains(student_id):
            raise ValueError(f"{student_id} already requested check-in")
        self._queue.enqueue(student_id)
        self._status.put(student_id, QUEUED)

    def process_next(self) -> Any:
        """Process the next student in the check-in queue (None if empty)."""
        if self._queue.is_empty():
            return None
        student_id = self._queue.dequeue()
        self._status.put(student_id, CHECKED_IN)
        self._checked_in.append(student_id)
        return student_id

    def verify_placement(self, student_id: str) -> Optional[str]:
        """Return the student's room_id, or None if the student has no room."""
        if not self._result.assignments.contains(student_id):
            return None
        return self._result.assignments.get(student_id)

    def issue_item(self, student_id: str, item_name: str, quantity: int) -> None:
        """Record an item issued to a checked-in student (increments if already issued)."""
        if not self._is_checked_in(student_id):
            raise ValueError(f"{student_id} is not checked in")
        new_item = IssuedItem(student_id, item_name, quantity)
        existing = self._issued.find(new_item)
        if existing is not None:
            existing.quantity += quantity
        else:
            self._issued.add(new_item)

    def return_item(self, student_id: str, item_name: str) -> Any:
        """Record the return of an issued item for a student."""
        probe = IssuedItem(student_id, item_name, 1)
        if self._issued.find(probe) is None:
            raise ValueError("no such issued item (or already returned)")
        self._issued.remove(probe)

    def list_issued_items(self, student_id: Optional[str] = None) -> DynamicArray:
        """Return a DynamicArray of issued items, optionally filtered by student_id."""
        all_items = self._issued.to_dynamic_array()
        if student_id is None:
            return all_items
        filtered = DynamicArray()
        for index in range(all_items.size()):
            item = all_items.get(index)
            if item.student_id == student_id:
                filtered.append(item)
        return filtered

    def update_issued_item_quantity(
        self,
        student_id: str,
        item_name: str,
        quantity: int,
    ) -> IssuedItem:
        """Update the quantity of an existing issued item and return it."""
        if not isinstance(quantity, int) or quantity <= 0:
            raise ValueError("quantity must be a positive whole number")
        probe = IssuedItem(student_id, item_name, 1)
        existing = self._issued.find(probe)
        if existing is None:
            raise ValueError("no such issued item")
        existing.quantity = quantity
        return existing

    def occupancy(self, room_id: str) -> Any:
        """Return the occupancy information for the given room ID."""
        for index in range(self._rooms.size()):
            room = self._rooms.get(index)
            if room.room_id == room_id:
                return room.occupied
        raise ValueError(f"unknown room {room_id}")

    def get_student_status(self, student_id: str) -> Optional[str]:
        """Return QUEUED, CHECKED_IN, or None for the given student_id."""
        if not self._status.contains(student_id):
            return None
        return self._status.get(student_id)

    def get_queued_students(self) -> DynamicArray:
        """Return a DynamicArray of student IDs currently in the check-in queue."""
        queued = DynamicArray()
        count = self._queue.size()
        for _ in range(count):
            student_id = self._queue.dequeue()
            queued.append(student_id)
            self._queue.enqueue(student_id)
        return queued

    def get_checked_in_students(self) -> DynamicArray:
        """Return a DynamicArray of currently checked-in student IDs."""
        checked = DynamicArray()
        for index in range(self._checked_in.size()):
            checked.append(self._checked_in.get(index))
        return checked

    def cancel_checkin(self, student_id: str) -> None:
        """Cancel a pending queued check-in request for student_id."""
        if self.get_student_status(student_id) != QUEUED:
            raise ValueError(f"{student_id} is not queued for check-in")

        count = self._queue.size()
        for _ in range(count):
            current_id = self._queue.dequeue()
            if current_id != student_id:
                self._queue.enqueue(current_id)
        self._status.remove(student_id)

    def checkout_student(self, student_id: str) -> None:
        """Check out a currently checked-in student with no unreturned items."""
        if not self._is_checked_in(student_id):
            raise ValueError(f"{student_id} is not checked in")
        if not self.list_issued_items(student_id).is_empty():
            raise ValueError(f"{student_id} still has unreturned items")
        self._status.remove(student_id)
        for index in range(self._checked_in.size()):
            if self._checked_in.get(index) == student_id:
                self._checked_in.remove(index)
                break

    def _is_checked_in(self, student_id: str) -> bool:
        """Return True if the student has completed check-in."""
        return (
            self._status.contains(student_id)
            and self._status.get(student_id) == CHECKED_IN
        )