"""Dormitory room allocation algorithm and result container."""

from typing import Optional

from algorithms.sort import merge_sort
from structures.dynamic_array import DynamicArray
from structures.hash_table import HashTable
from structures.max_heap import MaxHeap


class AllocationResult:
    """Holds room assignments and the ordered waiting list after allocation."""

    def __init__(
        self,
        assignments: Optional[HashTable] = None,
        waiting_list: Optional[DynamicArray] = None,
    ) -> None:
        """Initialize an allocation result with assignments and a waiting list."""
        self.assignments: HashTable = (
            assignments if assignments is not None else HashTable()
        )
        self.waiting_list: DynamicArray = (
            waiting_list if waiting_list is not None else DynamicArray()
        )


def allocate(students: DynamicArray, rooms: DynamicArray) -> AllocationResult:
    """Allocate rooms to students by priority and return an AllocationResult."""
    if students is None or rooms is None:
        raise ValueError("students and rooms are required")

    ordered_rooms = merge_sort(
        rooms,
        key=lambda room: (room.dormitory, room.room_id),
    )

    initial_capacity = students.size() if students.size() > 0 else 4
    priority_queue = MaxHeap(initial_capacity)
    for index in range(students.size()):
        priority_queue.push(students.get(index))

    assignments = HashTable()
    seen_ids = HashTable()
    waiting_list = DynamicArray()
    room_index = 0
    total_rooms = ordered_rooms.size()

    while not priority_queue.is_empty():
        student = priority_queue.pop()
        if seen_ids.contains(student.student_id):
            raise ValueError(f"Duplicate student_id: {student.student_id}")
        seen_ids.put(student.student_id, True)

        # Advance past rooms that have no free beds left.
        while room_index < total_rooms:
            current_room = ordered_rooms.get(room_index)
            if current_room.occupied < current_room.capacity:
                break
            room_index += 1

        if room_index < total_rooms:
            assigned_room = ordered_rooms.get(room_index)
            assigned_room.occupied += 1
            assignments.put(student.student_id, assigned_room.room_id)
        else:
            waiting_list.append(student)

    return AllocationResult(assignments, waiting_list)


def _find_room(rooms: DynamicArray, room_id: str) -> object:
    """Return the Room with room_id or raise ValueError if missing."""
    for index in range(rooms.size()):
        room = rooms.get(index)
        if room.room_id == room_id:
            return room
    raise ValueError(f"Unknown room: {room_id}")


def get_room_roster(
    result: AllocationResult,
    students: DynamicArray,
    room_id: str,
) -> DynamicArray:
    """Return a DynamicArray of Students assigned to room_id."""
    roster = DynamicArray()
    for index in range(students.size()):
        student = students.get(index)
        if (
            result.assignments.contains(student.student_id)
            and result.assignments.get(student.student_id) == room_id
        ):
            roster.append(student)
    return roster


def get_waitlist_position(result: AllocationResult, student_id: str) -> int:
    """Return 1-based position of student_id in waiting_list, or -1 if absent."""
    for index in range(result.waiting_list.size()):
        if result.waiting_list.get(index).student_id == student_id:
            return index + 1
    return -1


def transfer_student(
    result: AllocationResult,
    rooms: DynamicArray,
    student_id: str,
    target_room_id: str,
) -> None:
    """Transfer a placed student to target_room_id if a bed is available."""
    if not result.assignments.contains(student_id):
        raise ValueError(f"Student has no placement: {student_id}")

    current_room_id = result.assignments.get(student_id)
    if current_room_id == target_room_id:
        raise ValueError(f"Student is already in room {target_room_id}")

    current_room = _find_room(rooms, current_room_id)
    target_room = _find_room(rooms, target_room_id)

    if target_room.occupied >= target_room.capacity:
        raise ValueError(f"Target room is full: {target_room_id}")

    current_room.occupied -= 1
    target_room.occupied += 1
    result.assignments.put(student_id, target_room_id)


def cancel_allocation(
    result: AllocationResult,
    rooms: DynamicArray,
    student_id: str,
) -> Optional[object]:
    """Cancel a student's placement and promote the next waitlisted student if any."""
    if not result.assignments.contains(student_id):
        raise ValueError(f"Student has no placement: {student_id}")

    freed_room_id = result.assignments.remove(student_id)
    freed_room = _find_room(rooms, freed_room_id)
    if freed_room.occupied > 0:
        freed_room.occupied -= 1

    if not result.waiting_list.is_empty():
        promoted = result.waiting_list.remove(0)
        freed_room.occupied += 1
        result.assignments.put(promoted.student_id, freed_room.room_id)
        return promoted

    return None
