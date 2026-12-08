"""Structured interactive menu-driven CLI for UniDorm Phase 2."""

from typing import Optional

from algorithms.allocation import (
    AllocationResult,
    allocate,
    cancel_allocation,
    get_room_roster,
    get_waitlist_position,
    transfer_student,
)
from algorithms.search import binary_search, linear_search
from algorithms.sort import merge_sort
from records.checkin import CheckInManager
from records.loader import load_rooms, load_students, save_rooms, save_students
from records.models import (
    Room,
    Student,
    add_room_to_dormitory,
    create_dormitory,
    delete_dormitory,
    delete_room,
    delete_student,
    find_room_index,
    remove_room_from_dormitory,
    update_dormitory,
    update_room,
    update_student,
)
from structures.dynamic_array import DynamicArray
from structures.hash_table import HashTable


import utils.transport
import utils.session
def _prompt(message: str) -> str:
    """Read a stripped line of input from the user."""
    return input(message).strip()


def _prompt_int(message: str) -> int:
    """Read an integer from the user, raising ValueError if invalid."""
    return int(_prompt(message))


def _build_student_index(students: DynamicArray) -> HashTable:
    """Build a HashTable mapping student_id -> Student for O(1) lookup."""
    table = HashTable()
    for index in range(students.size()):
        student = students.get(index)
        table.put(student.student_id, student)
    return table


def _build_dormitories_from_rooms(rooms: DynamicArray) -> DynamicArray:
    """Group loaded rooms into Dormitory objects inside a DynamicArray."""
    dormitories = DynamicArray()
    seen = HashTable()
    for index in range(rooms.size()):
        room = rooms.get(index)
        if not seen.contains(room.dormitory):
            dorm = create_dormitory(dormitories, room.dormitory)
            seen.put(room.dormitory, dorm)
        else:
            dorm = seen.get(room.dormitory)
        dorm.rooms.append(room)
    return dormitories


def _view_students(students: DynamicArray) -> None:
    """Display students either in loaded order or priority-sorted order."""
    if students.is_empty():
        print("No students loaded.")
        return

    sort_choice = _prompt("Sort by priority? (y/N): ").lower()
    display_list = merge_sort(students) if sort_choice == "y" else students

    print(f"\nStudents ({display_list.size()}):")
    for index in range(display_list.size()):
        student = display_list.get(index)
        print(
            f"  {index + 1}. {student.student_id} | {student.name} "
            f"| {student.location} | priority={student.priority}"
        )


def _view_rooms(rooms: DynamicArray) -> None:
    """Display rooms sorted by (dormitory, room_id)."""
    if rooms.is_empty():
        print("No rooms loaded.")
        return

    sorted_rooms = merge_sort(
        rooms, key=lambda room: (room.dormitory, room.room_id)
    )
    print(f"\nRooms ({sorted_rooms.size()}):")
    for index in range(sorted_rooms.size()):
        room = sorted_rooms.get(index)
        print(
            f"  {index + 1}. {room.dormitory} - {room.room_id}: "
            f"{room.occupied}/{room.capacity} occupied"
        )


def _students_rooms_menu(
    students: DynamicArray,
    rooms: DynamicArray,
    student_index: HashTable,
    dormitories: DynamicArray,
    result: Optional[AllocationResult],
    manager: Optional[CheckInManager],
) -> tuple:
    """Sub-menu for Student, Room, and CSV CRUD operations."""
    while True:
        print("\n--- Students, Rooms & CSV Menu ---")
        print("  1. Load students & rooms from CSV")
        print("  2. Save students & rooms to CSV")
        print("  3. Add student")
        print("  4. View students")
        print("  5. Update student")
        print("  6. Delete student")
        print("  7. Add room")
        print("  8. View rooms")
        print("  9. Update room")
        print(" 10. Delete room")
        print("  0. Back")
        choice = _prompt("Choose: ")

        if choice == "0":
            return students, rooms, student_index, dormitories, result, manager

        if choice == "1":
            s_path = _prompt("Students CSV [data/sample_students.csv]: ") or "data/sample_students.csv"
            r_path = _prompt("Rooms CSV [data/sample_rooms.csv]: ") or "data/sample_rooms.csv"
            try:
                students = load_students(s_path)
                rooms = load_rooms(r_path)
                student_index = _build_student_index(students)
                dormitories = _build_dormitories_from_rooms(rooms)
                result = None
                manager = None
                print(f"Loaded {students.size()} students and {rooms.size()} rooms.")
            except (FileNotFoundError, ValueError) as err:
                print(f"Load failed: {err}")

        elif choice == "2":
            s_path = _prompt("Save students CSV [data/sample_students.csv]: ") or "data/sample_students.csv"
            r_path = _prompt("Save rooms CSV [data/sample_rooms.csv]: ") or "data/sample_rooms.csv"
            try:
                save_students(s_path, students)
                save_rooms(r_path, rooms)
                print(f"Saved {students.size()} students and {rooms.size()} rooms.")
            except OSError as err:
                print(f"Save failed: {err}")

        elif choice == "3":
            student_id = _prompt("Student ID: ")
            if not student_id:
                print("Student ID cannot be empty.")
                continue
            if student_index.contains(student_id):
                print(f"Student {student_id} already exists.")
                continue
            name = _prompt("Name: ")
            location = _prompt("Location: ")
            try:
                priority = _prompt_int("Priority (0-100): ")
            except ValueError:
                print("Priority must be a whole number.")
                continue
            if priority < 0 or priority > 100:
                print("Priority must be between 0 and 100.")
                continue
            student = Student(student_id, name, location, priority)
            students.append(student)
            student_index.put(student_id, student)
            result = None
            manager = None
            print(f"Added {student_id}.")

        elif choice == "4":
            _view_students(students)

        elif choice == "5":
            student_id = _prompt("Student ID to update: ")
            name = _prompt("New name (blank to keep): ") or None
            location = _prompt("New location (blank to keep): ") or None
            raw_prio = _prompt("New priority 0-100 (blank to keep): ")
            try:
                priority = int(raw_prio) if raw_prio else None
                updated = update_student(students, student_id, name, location, priority)
                print(
                    f"Updated: {updated.student_id} | {updated.name} "
                    f"| {updated.location} | priority={updated.priority}"
                )
            except ValueError as err:
                print(f"Update failed: {err}")

        elif choice == "6":
            student_id = _prompt("Student ID to delete: ")
            try:
                removed = delete_student(students, student_id)
                student_index.remove(removed.student_id)
                result = None
                manager = None
                print(f"Deleted student {removed.student_id}.")
            except (ValueError, KeyError) as err:
                print(f"Delete failed: {err}")

        elif choice == "7":
            room_id = _prompt("Room ID: ")
            dormitory = _prompt("Dormitory: ")
            if not room_id or not dormitory:
                print("Room ID and dormitory are required.")
                continue
            if find_room_index(rooms, room_id) != -1:
                print(f"Room {room_id} already exists.")
                continue
            try:
                capacity = _prompt_int("Capacity: ")
            except ValueError:
                print("Capacity must be a whole number.")
                continue
            if capacity < 0:
                print("Capacity cannot be negative.")
                continue
            rooms.append(Room(room_id, dormitory, capacity))
            result = None
            manager = None
            print(f"Added {dormitory} - {room_id}.")

        elif choice == "8":
            _view_rooms(rooms)

        elif choice == "9":
            room_id = _prompt("Room ID to update: ")
            dormitory = _prompt("New dormitory (blank to keep): ") or None
            raw_cap = _prompt("New capacity (blank to keep): ")
            try:
                capacity = int(raw_cap) if raw_cap else None
                updated_room = update_room(rooms, room_id, dormitory, capacity)
                print(
                    f"Updated: {updated_room.dormitory} - {updated_room.room_id} "
                    f"({updated_room.occupied}/{updated_room.capacity})"
                )
            except ValueError as err:
                print(f"Update failed: {err}")

        elif choice == "10":
            room_id = _prompt("Room ID to delete: ")
            try:
                removed_room = delete_room(rooms, room_id)
                result = None
                manager = None
                print(f"Deleted room {removed_room.room_id}.")
            except ValueError as err:
                print(f"Delete failed: {err}")

        else:
            print("Invalid choice.")


def _dormitory_menu(dormitories: DynamicArray, rooms: DynamicArray) -> None:
    """Sub-menu for Dormitory CRUD operations."""
    while True:
        print("\n--- Dormitory Management Menu ---")
        print("  1. Create dormitory")
        print("  2. View dormitories")
        print("  3. Add room to dormitory")
        print("  4. Remove room from dormitory")
        print("  5. Rename dormitory")
        print("  6. Delete dormitory")
        print("  0. Back")
        choice = _prompt("Choose: ")

        if choice == "0":
            return
        if choice == "1":
            name = _prompt("Dormitory name: ")
            try:
                create_dormitory(dormitories, name)
                print(f"Created dormitory '{name}'.")
            except ValueError as err:
                print(f"Error: {err}")
        elif choice == "2":
            if dormitories.is_empty():
                print("No dormitories.")
                continue
            for index in range(dormitories.size()):
                dorm = dormitories.get(index)
                print(f"  {index + 1}. {dorm.name} ({dorm.rooms.size()} rooms)")
                for r_idx in range(dorm.rooms.size()):
                    room = dorm.rooms.get(r_idx)
                    print(f"     - {room.room_id}: {room.occupied}/{room.capacity}")
        elif choice == "3":
            dorm_name = _prompt("Dormitory name: ")
            room_id = _prompt("Existing room ID to attach: ")
            r_idx = find_room_index(rooms, room_id)
            if r_idx == -1:
                print(f"Room not found in rooms list: {room_id}")
                continue
            try:
                add_room_to_dormitory(dormitories, dorm_name, rooms.get(r_idx))
                print(f"Attached {room_id} to {dorm_name}.")
            except ValueError as err:
                print(f"Error: {err}")
        elif choice == "4":
            dorm_name = _prompt("Dormitory name: ")
            room_id = _prompt("Room ID to detach: ")
            try:
                remove_room_from_dormitory(dormitories, dorm_name, room_id)
                print(f"Removed {room_id} from {dorm_name}.")
            except ValueError as err:
                print(f"Error: {err}")
        elif choice == "5":
            old_name = _prompt("Current dormitory name: ")
            new_name = _prompt("New dormitory name: ")
            try:
                update_dormitory(dormitories, old_name, new_name)
                print(f"Renamed '{old_name}' to '{new_name}'.")
            except ValueError as err:
                print(f"Error: {err}")
        elif choice == "6":
            name = _prompt("Dormitory name to delete: ")
            try:
                delete_dormitory(dormitories, name)
                print(f"Deleted dormitory '{name}'.")
            except ValueError as err:
                print(f"Error: {err}")
        else:
            print("Invalid choice.")


def _search_menu(
    students: DynamicArray,
    rooms: DynamicArray,
    student_index: HashTable,
) -> None:
    """Sub-menu for HashTable lookup, linear_search, and binary_search."""
    while True:
        print("\n--- Search & Ranking Menu ---")
        print("  1. Lookup student by ID (HashTable)")
        print("  2. Search student by ID (linear_search)")
        print("  3. Search room by ID (binary_search)")
        print("  0. Back")
        choice = _prompt("Choose: ")

        if choice == "0":
            return
        if choice == "1":
            student_id = _prompt("Student ID: ")
            if not student_index.contains(student_id):
                print("Student not found.")
                continue
            student = student_index.get(student_id)
            print(
                f"Found: {student.student_id} | {student.name} "
                f"| {student.location} | priority={student.priority}"
            )
        elif choice == "2":
            student_id = _prompt("Student ID: ")
            idx = linear_search(
                students, student_id, key=lambda student: student.student_id
            )
            if idx == -1:
                print("Student not found.")
            else:
                student = students.get(idx)
                print(f"Found at index {idx}: {student.student_id} | {student.name}")
        elif choice == "3":
            room_id = _prompt("Room ID: ")
            sorted_rooms = merge_sort(rooms, key=lambda room: room.room_id)
            idx = binary_search(
                sorted_rooms, room_id, key=lambda room: room.room_id
            )
            if idx == -1:
                print("Room not found.")
            else:
                room = sorted_rooms.get(idx)
                print(
                    f"Found at sorted index {idx}: {room.dormitory} - "
                    f"{room.room_id} ({room.occupied}/{room.capacity})"
                )
        else:
            print("Invalid choice.")


def _allocation_menu(
    students: DynamicArray,
    rooms: DynamicArray,
    result: Optional[AllocationResult],
    manager: Optional[CheckInManager],
) -> tuple:
    """Sub-menu for running, viewing, transferring, and cancelling allocations."""
    while True:
        print("\n--- Room Allocation Menu ---")
        print("  1. Run allocation (allocate)")
        print("  2. View room roster")
        print("  3. Check student waitlist position")
        print("  4. Transfer student to another room")
        print("  5. Cancel student placement (auto-promotes waitlist)")
        print("  0. Back")
        choice = _prompt("Choose: ")

        if choice == "0":
            return result, manager

        if choice == "1":
            for index in range(rooms.size()):
                rooms.get(index).occupied = 0
            try:
                result = allocate(students, rooms)
                manager = CheckInManager(result, rooms)
            except ValueError as err:
                print(f"Allocation error: {err}")
                continue

            print(
                f"Allocation complete: {result.assignments.size()} placed, "
                f"{result.waiting_list.size()} on waiting list."
            )
            _view_rooms(rooms)
            if not result.waiting_list.is_empty():
                print("\nWaiting list (priority order):")
                for index in range(result.waiting_list.size()):
                    student = result.waiting_list.get(index)
                    print(
                        f"  {index + 1}. {student.student_id} | {student.name} "
                        f"| priority={student.priority}"
                    )

        elif choice in ("2", "3", "4", "5") and result is None:
            print("Run allocation first (option 1).")

        elif choice == "2":
            room_id = _prompt("Room ID: ")
            roster = get_room_roster(result, students, room_id)
            if roster.is_empty():
                print(f"No students assigned to {room_id}.")
            else:
                print(f"Roster for {room_id} ({roster.size()}):")
                for index in range(roster.size()):
                    student = roster.get(index)
                    print(f"  {index + 1}. {student.student_id} | {student.name}")

        elif choice == "3":
            student_id = _prompt("Student ID: ")
            pos = get_waitlist_position(result, student_id)
            if pos == -1:
                print(f"{student_id} is not on the waiting list.")
            else:
                print(f"{student_id} is #{pos} on the waiting list.")

        elif choice == "4":
            student_id = _prompt("Student ID: ")
            target_room_id = _prompt("Target Room ID: ")
            try:
                transfer_student(result, rooms, student_id, target_room_id)
                print(f"Transferred {student_id} to {target_room_id}.")
            except ValueError as err:
                print(f"Transfer failed: {err}")

        elif choice == "5":
            student_id = _prompt("Student ID to cancel: ")
            try:
                promoted = cancel_allocation(result, rooms, student_id)
                print(f"Cancelled allocation for {student_id}.")
                if promoted is not None:
                    print(f"Promoted {promoted.student_id} ({promoted.name}) from waitlist.")
            except ValueError as err:
                print(f"Cancel failed: {err}")

        else:
            print("Invalid choice.")


def _checkin_menu(manager: Optional[CheckInManager]) -> None:
    """Sub-menu for CheckInManager check-in and issued-items CRUD."""
    if manager is None:
        print("Run allocation first (Menu 4 -> 1) before check-in operations.")
        return

    while True:
        print("\n--- Check-In & Issued Items Menu ---")
        print("  1. Verify student placement")
        print("  2. Request check-in (enqueue)")
        print("  3. Cancel pending check-in")
        print("  4. Process next check-in (dequeue)")
        print("  5. View check-in queue & checked-in students")
        print("  6. Check room occupancy")
        print("  7. Check out student")
        print("  8. Issue item to checked-in student")
        print("  9. List issued items")
        print(" 10. Update issued item quantity")
        print(" 11. Return issued item")
        print("  0. Back")
        choice = _prompt("Choose: ")

        if choice == "0":
            return
        if choice == "1":
            student_id = _prompt("Student ID: ")
            placement = manager.verify_placement(student_id)
            status = manager.get_student_status(student_id)
            if placement is None:
                print(f"{student_id} has no room placement.")
            else:
                print(f"{student_id} -> room {placement} (status={status})")
        elif choice == "2":
            student_id = _prompt("Student ID: ")
            try:
                manager.request_checkin(student_id)
                print(f"{student_id} added to check-in queue.")
            except (ValueError, OverflowError) as err:
                print(f"Cannot enqueue: {err}")
        elif choice == "3":
            student_id = _prompt("Student ID to cancel: ")
            try:
                manager.cancel_checkin(student_id)
                print(f"Cancelled check-in for {student_id}.")
            except ValueError as err:
                print(f"Cannot cancel: {err}")
        elif choice == "4":
            processed = manager.process_next()
            if processed is None:
                print("Check-in queue is empty.")
            else:
                print(f"Processed check-in for {processed}.")
        elif choice == "5":
            queued = manager.get_queued_students()
            checked = manager.get_checked_in_students()
            print(f"Queued ({queued.size()}): " + ", ".join(
                queued.get(i) for i in range(queued.size())
            ))
            print(f"Checked-in ({checked.size()}): " + ", ".join(
                checked.get(i) for i in range(checked.size())
            ))
        elif choice == "6":
            room_id = _prompt("Room ID: ")
            try:
                print(f"Room {room_id} occupancy: {manager.occupancy(room_id)}")
            except ValueError as err:
                print(f"Error: {err}")
        elif choice == "7":
            student_id = _prompt("Student ID to check out: ")
            try:
                manager.checkout_student(student_id)
                print(f"Checked out {student_id}.")
            except ValueError as err:
                print(f"Cannot check out: {err}")
        elif choice == "8":
            student_id = _prompt("Student ID: ")
            item_name = _prompt("Item name: ")
            try:
                quantity = _prompt_int("Quantity: ")
                manager.issue_item(student_id, item_name, quantity)
                print(f"Issued {quantity}x {item_name} to {student_id}.")
            except ValueError as err:
                print(f"Cannot issue item: {err}")
        elif choice == "9":
            student_id = _prompt("Filter by Student ID (blank for all): ") or None
            items = manager.list_issued_items(student_id)
            if items.is_empty():
                print("No issued items.")
            else:
                for index in range(items.size()):
                    item = items.get(index)
                    print(
                        f"  {index + 1}. {item.student_id} | {item.item_name} "
                        f"x{item.quantity}"
                    )
        elif choice == "10":
            student_id = _prompt("Student ID: ")
            item_name = _prompt("Item name: ")
            try:
                quantity = _prompt_int("New quantity: ")
                updated = manager.update_issued_item_quantity(
                    student_id, item_name, quantity
                )
                print(f"Updated {updated.student_id} {updated.item_name} -> x{updated.quantity}.")
            except ValueError as err:
                print(f"Cannot update item: {err}")
        elif choice == "11":
            student_id = _prompt("Student ID: ")
            item_name = _prompt("Item name: ")
            try:
                manager.return_item(student_id, item_name)
                print(f"Returned {item_name} for {student_id}.")
            except ValueError as err:
                print(f"Cannot return item: {err}")
        else:
            print("Invalid choice.")


def _run_quick_demo() -> None:
    """Run an automated end-to-end showcase with the sample CSV files."""
    students = load_students("data/sample_students.csv")
    rooms = load_rooms("data/sample_rooms.csv")
    result = allocate(students, rooms)
    manager = CheckInManager(result, rooms)
    ranked = merge_sort(students)

    placed_id = ranked.get(0).student_id
    waitlisted_id = result.waiting_list.get(0).student_id

    print("\n--- Quick Automated Demo ---")
    print(
        f"Loaded {students.size()} students and {rooms.size()} rooms -> "
        f"{result.assignments.size()} placed, {result.waiting_list.size()} waitlisted."
    )
    print(f"Top student {placed_id} -> room {manager.verify_placement(placed_id)}")
    print(f"Waitlisted student {waitlisted_id} -> room {manager.verify_placement(waitlisted_id)}")
    manager.request_checkin(placed_id)
    print(f"Checked in: {manager.process_next()}")
    manager.issue_item(placed_id, "Key", 1)
    manager.update_issued_item_quantity(placed_id, "Key", 2)
    manager.return_item(placed_id, "Key")
    manager.checkout_student(placed_id)
    print(f"Issued, updated, returned Key, and checked out {placed_id} successfully.")


def main() -> None:
    """Run the structured interactive UniDorm Phase 2 menu."""
    students = load_students("data/sample_students.csv")
    rooms = load_rooms("data/sample_rooms.csv")
    student_index = _build_student_index(students)
    dormitories = _build_dormitories_from_rooms(rooms)
    result: Optional[AllocationResult] = None
    manager: Optional[CheckInManager] = None

    print("=== UniDorm Phase 2 Interactive System ===")
    print(
        f"Preloaded {students.size()} students and {rooms.size()} rooms "
        "from data/sample_*.csv."
    )

    while True:
        print("\n=== Main Menu ===")
        print("  1. Students, Rooms & CSV (CRUD)")
        print("  2. Dormitories (CRUD)")
        print("  3. Search & Lookup")
        print("  4. Room Allocation (Run / Roster / Transfer / Cancel)")
        print("  5. Check-In & Issued Items")
        print("  6. Quick Automated Demo")
        print("  0. Exit")

        choice = _prompt("Select an option: ")

        if choice == "0":
            print("Exiting UniDorm.")
            break
        if choice == "1":
            students, rooms, student_index, dormitories, result, manager = (
                _students_rooms_menu(
                    students, rooms, student_index, dormitories, result, manager
                )
            )
        elif choice == "2":
            _dormitory_menu(dormitories, rooms)
        elif choice == "3":
            _search_menu(students, rooms, student_index)
        elif choice == "4":
            result, manager = _allocation_menu(students, rooms, result, manager)
        elif choice == "5":
            _checkin_menu(manager)
        elif choice == "6":
            _run_quick_demo()
        else:
            print("Invalid option. Please choose 0-6.")


if __name__ == "__main__":
    main()
