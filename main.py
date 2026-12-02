"""Live demonstration script for UniDorm Phase 2."""

import os
import time
from pathlib import Path
from typing import Any, Callable, Tuple

from algorithms.allocation import allocate
from algorithms.search import binary_search, linear_search
from algorithms.sort import merge_sort
from records.checkin import CheckInManager
from records.loader import load_rooms, load_students
from structures.dynamic_array import DynamicArray
from structures.hash_table import HashTable

BASE_DIR = Path(__file__).resolve().parent
STUDENTS_CSV = str(BASE_DIR / "data" / "sample_students.csv")
ROOMS_CSV = str(BASE_DIR / "data" / "sample_rooms.csv")


# ---------------------------------------------------------------------------
# Original scripted demo (unchanged). Menu option 10 runs it.
# ---------------------------------------------------------------------------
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


# ---------------------------------------------------------------------------
# Interactive demo
# ---------------------------------------------------------------------------
class DemoState:
    """Holds everything the interactive demo works on."""

    def __init__(self, students: DynamicArray, rooms: DynamicArray) -> None:
        """Index the students by ID and start with no allocation yet."""
        self.students = students
        self.rooms = rooms
        self.lookup = HashTable()
        for index in range(students.size()):
            student = students.get(index)
            self.lookup.put(student.student_id, student)
        self.result: Any = None
        self.manager: Any = None


def ask_text(prompt: str) -> str:
    """Keep asking until the user types something."""
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("  Please type a value.")


def ask_int(prompt: str, low: int, high: int) -> int:
    """Keep asking until the user types a whole number in [low, high]."""
    while True:
        raw = input(prompt).strip()
        try:
            number = int(raw)
        except ValueError:
            print("  Please type a whole number.")
            continue
        if low <= number <= high:
            return number
        print(f"  The number must be between {low} and {high}.")


def print_header(title: str) -> None:
    """Print a section title."""
    print(f"\n--- {title} ---")


# ----- Data: dynamic array + hash table -----
def show_students(state: DemoState) -> None:
    """List every student in load order."""
    print_header(f"Students ({state.students.size()})")
    if state.students.is_empty():
        print("  No students loaded.")
        return
    for index in range(state.students.size()):
        s = state.students.get(index)
        print(f"  {s.student_id} | {s.name} | {s.location} | priority={s.priority}")


def lookup_student(state: DemoState) -> None:
    """Find a registered student by ID (hash table) and show their full profile."""
    print_header("Student lookup (hash table)")
    student_id = ask_text("  Enter student ID: ").upper()
    if not state.lookup.contains(student_id
    ):
        print(f"  {student_id} is not a registered student.")
        return
    s = state.lookup.get(student_id)
    print(f"  ID       : {s.student_id}")
    print(f"  Name     : {s.name}")
    print(f"  Location : {s.location}")
    print(f"  Priority : {s.priority}")

    ranked = merge_sort(state.students)
    for index in range(ranked.size()):
        if ranked.get(index).student_id == student_id:
            print(f"  Rank     : {index + 1} of {ranked.size()} (served in this order)")
            break

    if state.manager is None:
        print("  Room     : not allocated yet (run room allocation, option 4)")
        return
    room_id = state.manager.verify_placement(student_id)
    if room_id is not None:
        print(f"  Room     : {room_id}")
        return
    waiting = state.result.waiting_list
    for index in range(waiting.size()):
        if waiting.get(index).student_id == student_id:
            print(f"  Room     : none, waiting list position {index + 1}")
            return
    print("  Room     : none")


# ----- Priority: merge sort -----
def show_ranking(state: DemoState) -> None:
    """Show all students ranked by priority (ties: smaller ID first)."""
    print_header("Priority ranking (merge sort, ties: smaller ID first)")
    ranked = merge_sort(state.students)
    for index in range(ranked.size()):
        s = ranked.get(index)
        print(f"  {index + 1:>2}. {s.student_id} | {s.name} | priority={s.priority}")


# ----- Allocation -----
def run_allocation(state: DemoState) -> None:
    """Allocate rooms from a fresh copy of the room data."""
    print_header("Room allocation")
    if state.students.is_empty():
        print("  No students to allocate.")
        return
    state.rooms = load_rooms(ROOMS_CSV)  # fresh rooms, occupied = 0
    state.result = allocate(state.students, state.rooms)
    state.manager = CheckInManager(state.result, state.rooms)
    print(
        f"  Allocation complete: {state.result.assignments.size()} placed, "
        f"{state.result.waiting_list.size()} on waiting list."
    )
    print("  Check-in queue and issued items were reset for the new allocation.")


def show_rooms(state: DemoState) -> None:
    """Show occupied/capacity for every room."""
    print_header("Room occupancy")
    sorted_rooms = merge_sort(state.rooms, key=lambda room: room.room_id)
    for index in range(sorted_rooms.size()):
        r = sorted_rooms.get(index)
        print(f"  {r.dormitory} - {r.room_id}: {r.occupied}/{r.capacity}")
    if state.result is None:
        print("  (Allocation has not been run yet.)")


def show_waiting_list(state: DemoState) -> None:
    """Show students who did not get a bed."""
    print_header("Waiting list")
    if state.result is None:
        print("  Run allocation first (option 4).")
        return
    if state.result.waiting_list.is_empty():
        print("  Nobody is waiting. Everyone got a bed.")
        return
    for index in range(state.result.waiting_list.size()):
        s = state.result.waiting_list.get(index)
        print(f"  {index + 1}. {s.student_id} | {s.name} | priority={s.priority}")


# ----- Check-in: circular queue + linked list -----
def checkin_menu(state: DemoState) -> None:
    """Sub-menu for check-in, verification and issued items."""
    if state.manager is None:
        print("\n  Run allocation first (option 4).")
        return
    manager = state.manager
    while True:
        print_header("Check-in and issued items")
        print("  1. Request check-in for a student")
        print("  2. Process the next student in the queue")
        print("  3. Verify a student's placement")
        print("  4. Issue an item to a student")
        print("  5. Return an item")
        print("  6. Show a room's occupancy")
        print("  0. Back to main menu")
        choice = input("  Choose: ").strip()
        try:
            if choice == "0":
                return
            elif choice == "1":
                student_id = ask_text("  Student ID: ")
                manager.request_checkin(student_id)
                print(f"  {student_id} joined the check-in queue.")
            elif choice == "2":
                student_id = manager.process_next()
                if student_id is None:
                    print("  The queue is empty.")
                else:
                    print(f"  {student_id} is now checked in.")
            elif choice == "3":
                student_id = ask_text("  Student ID: ")
                room_id = manager.verify_placement(student_id)
                if room_id is None:
                    print(f"  {student_id} has no room (waiting list or unknown ID).")
                else:
                    print(f"  {student_id} is placed in room {room_id}.")
            elif choice == "4":
                student_id = ask_text("  Student ID: ")
                item_name = ask_text("  Item name: ")
                quantity = ask_int("  Quantity (1-100): ", 1, 100)
                manager.issue_item(student_id, item_name, quantity)
                print(f"  Issued {quantity} x {item_name} to {student_id}.")
            elif choice == "5":
                student_id = ask_text("  Student ID: ")
                item_name = ask_text("  Item name: ")
                manager.return_item(student_id, item_name)
                print(f"  {item_name} returned by {student_id}.")
            elif choice == "6":
                room_id = ask_text("  Room ID: ")
                print(f"  Room {room_id} occupancy: {manager.occupancy(room_id)}")
            else:
                print("  Invalid option.")
        except (ValueError, IndexError, KeyError) as err:
            print(f"  Rejected: {err}")


# ----- Search timing -----
def time_search(action: Callable[[], Any], repeats: int) -> Tuple[Any, float]:
    """Run `action` many times and return (last result, average nanoseconds)."""
    result: Any = None
    start = time.perf_counter_ns()
    for _ in range(repeats):
        result = action()
    elapsed = time.perf_counter_ns() - start
    return result, elapsed / repeats


def format_time(nanoseconds: float) -> str:
    """Format nanoseconds as microseconds."""
    return f"{nanoseconds / 1000:.3f} us"


def search_students(state: DemoState) -> None:
    """Compare linear search, binary search and hash lookup on the loaded students."""
    print_header("Search a student: linear vs binary vs hash table")
    if state.students.is_empty():
        print("  No students loaded.")
        return
    target = ask_text("  Student ID to search for: ")

    # merge_sort on students ignores `key`, so we search over the ID strings.
    unsorted_ids = DynamicArray()
    for index in range(state.students.size()):
        unsorted_ids.append(state.students.get(index).student_id)
    sorted_ids = merge_sort(unsorted_ids)

    repeats = 1000
    linear_index, linear_ns = time_search(lambda: linear_search(unsorted_ids, target), repeats)
    binary_index, binary_ns = time_search(lambda: binary_search(sorted_ids, target), repeats)
    _, hash_ns = time_search(
        lambda: state.lookup.get(target) if state.lookup.contains(target) else None, repeats
    )

    found = "found" if linear_index != -1 else "NOT found"
    print(f"  {target}: {found} ({state.students.size()} students, average of {repeats} runs)")
    print(f"  Linear search : index {linear_index:>3} | {format_time(linear_ns)}")
    print(f"  Binary search : index {binary_index:>3} | {format_time(binary_ns)}")
    print(f"  Hash lookup   : {' ' * 9} | {format_time(hash_ns)}")
    print("  Note: binary search needs sorted data and its time excludes the sort.")
    print("  With so few students the times are close. Try option 9 for a big dataset.")


def search_large(state: DemoState) -> None:
    """Compare linear and binary search on a large generated list of IDs."""
    print_header("Search timing on a large dataset")
    size = ask_int("  Number of IDs to generate (100-100000): ", 100, 100000)
    ids = DynamicArray()
    for number in range(size):
        ids.append(f"ID{number:06d}")  # already in sorted order
    target = f"ID{size - 1:06d}"  # last item: worst case for linear search

    linear_repeats, binary_repeats = 20, 2000
    linear_index, linear_ns = time_search(lambda: linear_search(ids, target), linear_repeats)
    binary_index, binary_ns = time_search(lambda: binary_search(ids, target), binary_repeats)

    print(f"  Searching for {target} among {size} IDs (worst case for linear search)")
    print(f"  Linear search : index {linear_index} | {format_time(linear_ns)}  (O(n))")
    print(f"  Binary search : index {binary_index} | {format_time(binary_ns)}  (O(log n))")
    if binary_ns > 0:
        print(f"  Binary search was about {linear_ns / binary_ns:.0f}x faster.")


def run_scripted_demo(state: DemoState) -> None:
    """Run the original non-interactive demo."""
    main()


MENU_TEXT = """
================ UniDorm Phase 2 ================
 DATA (dynamic array, hash table)
   1. Show all registered students
   2. Look up a student by ID (full profile)
 PRIORITY (merge sort)
   3. Show priority ranking
 ALLOCATION (max heap)
   4. Run room allocation
   5. Show room occupancy
   6. Show waiting list
 CHECK-IN (circular queue, linked list)
   7. Check-in and issued items
 SEARCHING
   8. Search a student: linear vs binary vs hash
   9. Search timing on a large dataset
 OTHER
  10. Run the full scripted demo
   0. Exit
================================================="""


def run_menu() -> None:
    """Show the main menu and run the chosen action until the user exits."""
    try:
        students = load_students(STUDENTS_CSV)
        rooms = load_rooms(ROOMS_CSV)
    except FileNotFoundError as err:
        print(f"Data file missing: {err}")
        return
    except ValueError as err:
        print(f"Bad data file: {err}")
        return

    state = DemoState(students, rooms)
    # Menu choice -> function, stored in our own HashTable.
    actions = HashTable()
    actions.put("1", show_students)
    actions.put("2", lookup_student)
    actions.put("3", show_ranking)
    actions.put("4", run_allocation)
    actions.put("5", show_rooms)
    actions.put("6", show_waiting_list)
    actions.put("7", checkin_menu)
    actions.put("8", search_students)
    actions.put("9", search_large)
    actions.put("10", run_scripted_demo)

    print("=== UniDorm Phase 2 Live Demo ===")
    print(f"Loaded {students.size()} students and {rooms.size()} rooms.")
    while True:
        print(MENU_TEXT)
        try:
            choice = input("Choose an option: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            return
        if choice == "0":
            print("Goodbye.")
            return
        if not actions.contains(choice):
            print("  Invalid option. Type a number from the menu.")
            continue
        action = actions.get(choice)
        try:
            action(state)
            input("\nPress Enter to return to the menu...")
        except (EOFError, KeyboardInterrupt):
            print("\n  Cancelled.")
        except Exception as err:  # keep the demo alive in front of the class
            print(f"  Something went wrong: {err}")


if __name__ == "__main__":
    os.chdir(BASE_DIR)  # so relative data paths work from any starting folder
    run_menu()