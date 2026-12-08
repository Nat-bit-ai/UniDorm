"""Interactive menu-driven live demo for UniDorm Phase 2."""

from typing import Optional

from algorithms.allocation import AllocationResult, allocate
from algorithms.search import binary_search, linear_search
from algorithms.sort import merge_sort
from records.checkin import CheckInManager
from records.loader import load_rooms, load_students
from records.models import Room, Student
from structures.dynamic_array import DynamicArray
from structures.hash_table import HashTable


def _prompt(message: str) -> str:
    """Read a stripped line of input from the user."""
    return input(message).strip()


def _prompt_int(message: str) -> int:
    """Read an integer from the user, raising ValueError if invalid."""
    raw_value = _prompt(message)
    return int(raw_value)


def _build_student_index(students: DynamicArray) -> HashTable:
    """Build a HashTable mapping student_id -> Student for O(1) lookup."""
    table = HashTable()
    for index in range(students.size()):
        student = students.get(index)
        table.put(student.student_id, student)
    return table


def _load_data_interactive(
    current_students: DynamicArray,
    current_rooms: DynamicArray,
) -> tuple:
    """Load students and rooms from CSV paths (defaults on empty input)."""
    students_path = _prompt(
        "Students CSV path [data/sample_students.csv]: "
    ) or "data/sample_students.csv"
    rooms_path = _prompt(
        "Rooms CSV path [data/sample_rooms.csv]: "
    ) or "data/sample_rooms.csv"

    try:
        loaded_students = load_students(students_path)
        loaded_rooms = load_rooms(rooms_path)
    except (FileNotFoundError, ValueError) as err:
        print(f"Error loading files: {err}")
        return current_students, current_rooms, None, None

    total_beds = 0
    for index in range(loaded_rooms.size()):
        total_beds += loaded_rooms.get(index).capacity

    print(
        f"Loaded {loaded_students.size()} students and "
        f"{loaded_rooms.size()} rooms ({total_beds} total beds)."
    )
    return loaded_students, loaded_rooms, None, None


def _add_student_interactive(
    students: DynamicArray,
    student_index: HashTable,
) -> None:
    """Add a new Student record interactively."""
    student_id = _prompt("Student ID (e.g. UGR/1000/17): ")
    if not student_id:
        print("Student ID cannot be empty.")
        return
    if student_index.contains(student_id):
        print(f"Student {student_id} already exists.")
        return

    name = _prompt("Name: ")
    location = _prompt("Home location: ")
    try:
        priority = _prompt_int("Priority (0-100): ")
    except ValueError:
        print("Priority must be a whole number.")
        return

    if priority < 0 or priority > 100:
        print("Priority must be between 0 and 100.")
        return

    student = Student(student_id, name, location, priority)
    students.append(student)
    student_index.put(student_id, student)
    print(f"Added {student.student_id} ({student.name}, priority={student.priority}).")


def _add_room_interactive(rooms: DynamicArray) -> None:
    """Add a new Room record interactively."""
    room_id = _prompt("Room ID (e.g. R004): ")
    dormitory = _prompt("Dormitory (e.g. Dorm 402): ")
    if not room_id or not dormitory:
        print("Room ID and dormitory cannot be empty.")
        return
    try:
        capacity = _prompt_int("Capacity: ")
    except ValueError:
        print("Capacity must be a whole number.")
        return
    if capacity < 0:
        print("Capacity cannot be negative.")
        return

    rooms.append(Room(room_id, dormitory, capacity))
    print(f"Added {dormitory} - {room_id} (capacity={capacity}).")


def _view_students(students: DynamicArray) -> None:
    """Display students either in loaded order or priority-sorted order."""
    if students.is_empty():
        print("No students loaded.")
        return

    order_choice = _prompt("Sort by priority? (y/N): ").lower()
    display_list = merge_sort(students) if order_choice == "y" else students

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


def _search_menu(students: DynamicArray, rooms: DynamicArray, student_index: HashTable) -> None:
    """Search for a student or room using HashTable, linear_search, or binary_search."""
    print("\nSearch Options:")
    print("  1. Lookup student by ID (HashTable)")
    print("  2. Search student by ID (linear_search)")
    print("  3. Search room by ID (binary_search)")
    choice = _prompt("Choose (1-3): ")

    if choice == "1":
        student_id = _prompt("Enter student ID: ")
        if not student_index.contains(student_id):
            print("Student not found.")
            return
        student = student_index.get(student_id)
        print(
            f"Found: {student.student_id} | {student.name} "
            f"| {student.location} | priority={student.priority}"
        )
    elif choice == "2":
        student_id = _prompt("Enter student ID: ")
        idx = linear_search(
            students, student_id, key=lambda student: student.student_id
        )
        if idx == -1:
            print("Student not found.")
        else:
            student = students.get(idx)
            print(f"Found at index {idx}: {student.student_id} | {student.name}")
    elif choice == "3":
        room_id = _prompt("Enter room ID: ")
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
        print("Invalid search option.")


def _run_allocation_step(
    students: DynamicArray,
    rooms: DynamicArray,
) -> tuple:
    """Reset room occupancy, run allocate(), and return (result, manager)."""
    for index in range(rooms.size()):
        rooms.get(index).occupied = 0

    result = allocate(students, rooms)
    manager = CheckInManager(result, rooms)

    print(
        f"\nAllocation complete: {result.assignments.size()} placed, "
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
    return result, manager


def _checkin_menu(manager: Optional[CheckInManager]) -> None:
    """Interactive sub-menu for CheckInManager operations."""
    if manager is None:
        print("Run allocation first (option 7) before check-in operations.")
        return

    while True:
        print("\nCheck-In & Issued Items Menu:")
        print("  1. Verify student placement")
        print("  2. Request check-in (enqueue)")
        print("  3. Process next check-in (dequeue)")
        print("  4. Check room occupancy")
        print("  5. Issue item to checked-in student")
        print("  6. Return issued item")
        print("  0. Back to main menu")
        choice = _prompt("Choose: ")

        if choice == "0":
            return
        if choice == "1":
            student_id = _prompt("Student ID: ")
            placement = manager.verify_placement(student_id)
            if placement is None:
                print(f"{student_id} has no room placement.")
            else:
                print(f"{student_id} is assigned to room {placement}.")
        elif choice == "2":
            student_id = _prompt("Student ID: ")
            try:
                manager.request_checkin(student_id)
                print(f"{student_id} added to check-in queue.")
            except (ValueError, OverflowError) as err:
                print(f"Cannot enqueue: {err}")
        elif choice == "3":
            processed = manager.process_next()
            if processed is None:
                print("Check-in queue is empty.")
            else:
                print(f"Processed check-in for {processed}.")
        elif choice == "4":
            room_id = _prompt("Room ID: ")
            try:
                print(f"Room {room_id} occupancy: {manager.occupancy(room_id)}")
            except ValueError as err:
                print(f"Error: {err}")
        elif choice == "5":
            student_id = _prompt("Student ID: ")
            item_name = _prompt("Item name (e.g. Key, Pillow): ")
            try:
                quantity = _prompt_int("Quantity: ")
                manager.issue_item(student_id, item_name, quantity)
                print(f"Issued {quantity}x {item_name} to {student_id}.")
            except ValueError as err:
                print(f"Cannot issue item: {err}")
        elif choice == "6":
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
    manager.return_item(placed_id, "Key")
    print(f"Issued and returned Key for {placed_id} successfully.")


def main() -> None:
    """Run the interactive UniDorm Phase 2 menu."""
    students = load_students("data/sample_students.csv")
    rooms = load_rooms("data/sample_rooms.csv")
    student_index = _build_student_index(students)
    result: Optional[AllocationResult] = None
    manager: Optional[CheckInManager] = None

    print("=== UniDorm Phase 2 Interactive Demo ===")
    print(
        f"Preloaded {students.size()} students and {rooms.size()} rooms "
        "from data/sample_*.csv."
    )

    while True:
        print("\nMain Menu:")
        print("  1. Load students & rooms from CSV")
        print("  2. Add a student")
        print("  3. Add a room")
        print("  4. View students")
        print("  5. View rooms")
        print("  6. Search student / room")
        print("  7. Run room allocation")
        print("  8. Check-in & issued items")
        print("  9. Run quick automated demo")
        print("  0. Exit")

        choice = _prompt("Select an option: ")

        if choice == "0":
            print("Exiting UniDorm demo.")
            break
        if choice == "1":
            students, rooms, result, manager = _load_data_interactive(students, rooms)
            student_index = _build_student_index(students)
        elif choice == "2":
            _add_student_interactive(students, student_index)
            result = None
            manager = None
        elif choice == "3":
            _add_room_interactive(rooms)
            result = None
            manager = None
        elif choice == "4":
            _view_students(students)
        elif choice == "5":
            _view_rooms(rooms)
        elif choice == "6":
            _search_menu(students, rooms, student_index)
        elif choice == "7":
            result, manager = _run_allocation_step(students, rooms)
        elif choice == "8":
            _checkin_menu(manager)
        elif choice == "9":
            _run_quick_demo()
        else:
            print("Invalid option. Please choose 0-9.")


if __name__ == "__main__":
    main()
