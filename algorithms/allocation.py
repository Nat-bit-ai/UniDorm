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
