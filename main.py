"""Live demonstration script for UniDorm Phase 2."""

from algorithms.allocation import allocate
from algorithms.search import binary_search, linear_search
from algorithms.sort import merge_sort
from records.checkin import CheckInManager
from records.loader import load_rooms, load_students
from structures.hash_table import HashTable


import utils.transport
import utils.session
def main() -> None:
    """Run an end-to-end demonstration of UniDorm data structures and allocation."""
    students = load_students("data/sample_students.csv")
    rooms = load_rooms("data/sample_rooms.csv")

    total_beds = 0
    for index in range(rooms.size()):
        total_beds += rooms.get(index).capacity

    print("=== UniDorm Phase 2 Live Demo ===")
    print(f"Loaded {students.size()} students and {rooms.size()} rooms ({total_beds} total beds).")

    # Index students by ID in HashTable for O(1) lookup and sort by priority.
    student_lookup = HashTable()
    for index in range(students.size()):
        student = students.get(index)
        student_lookup.put(student.student_id, student)

    ranked_students = merge_sort(students)
    print("\nTop 5 students by priority (tie-break by smaller student_id):")
    top_count = 5 if ranked_students.size() >= 5 else ranked_students.size()
    for index in range(top_count):
        student = ranked_students.get(index)
        print(
            f"  {index + 1}. {student.student_id} | {student.name} "
            f"| {student.location} | priority={student.priority}"
        )

    # Run dormitory allocation.
    result = allocate(students, rooms)
    print(
        f"\nAllocation complete: {result.assignments.size()} placed, "
        f"{result.waiting_list.size()} on waiting list."
    )

    print("\nRoom occupancy after allocation:")
    sorted_rooms = merge_sort(rooms, key=lambda room: room.room_id)
    for index in range(sorted_rooms.size()):
        room = sorted_rooms.get(index)
        print(f"  {room.dormitory} - {room.room_id}: {room.occupied}/{room.capacity}")

    print("\nWaiting list (priority order):")
    for index in range(result.waiting_list.size()):
        student = result.waiting_list.get(index)
        print(
            f"  {index + 1}. {student.student_id} | {student.name} "
            f"| priority={student.priority}"
        )

    # Demonstrate linear_search and binary_search on rooms.
    linear_idx = linear_search(rooms, "R002", key=lambda room: room.room_id)
    binary_idx = binary_search(sorted_rooms, "R002", key=lambda room: room.room_id)
    print(
        f"\nSearch for room R002: linear_search index={linear_idx}, "
        f"binary_search index={binary_idx}."
    )

    # Demonstrate CheckInManager: placement verification, FIFO queue, and issued items.
    manager = CheckInManager(result, rooms)
    placed_id = ranked_students.get(0).student_id
    second_placed_id = ranked_students.get(1).student_id
    waitlisted_id = result.waiting_list.get(0).student_id

    print("\nCheck-in and verification:")
    print(f"  verify_placement({placed_id}) -> {manager.verify_placement(placed_id)}")
    print(f"  verify_placement({waitlisted_id}) -> {manager.verify_placement(waitlisted_id)}")

    try:
        manager.request_checkin(waitlisted_id)
    except ValueError as err:
        print(f"  Rejected unplaced check-in ({waitlisted_id}): {err}")

    manager.request_checkin(placed_id)
    manager.request_checkin(second_placed_id)
    print(f"  process_next() -> {manager.process_next()} checked in")
    print(f"  process_next() -> {manager.process_next()} checked in")

    placed_student = student_lookup.get(placed_id)
    assigned_room_id = manager.verify_placement(placed_id)
    print(
        f"  {placed_student.name} ({placed_id}) room {assigned_room_id} "
        f"occupancy={manager.occupancy(assigned_room_id)}"
    )

    # Demonstrate issued items linked list via CheckInManager.
    manager.issue_item(placed_id, "Key", 1)
    manager.issue_item(placed_id, "Pillow", 1)
    print(f"\nIssued Key and Pillow to {placed_id}.")
    manager.return_item(placed_id, "Key")
    print(f"Returned Key for {placed_id}.")

    try:
        manager.return_item(placed_id, "Key")
    except ValueError as err:
        print(f"Double-return blocked as expected: {err}")


if __name__ == "__main__":
    main()
