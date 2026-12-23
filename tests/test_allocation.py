"""Unit tests for dormitory room allocation."""

import unittest

from algorithms.allocation import (
    AllocationResult,
    allocate,
    cancel_allocation,
    get_room_roster,
    get_waitlist_position,
    transfer_student,
)
from records.loader import load_rooms, load_students
from records.models import Room, Student
from structures.dynamic_array import DynamicArray


class TestAllocation(unittest.TestCase):
    """Tests for allocate() and AllocationResult edge cases."""

    def _make_students(self, records: tuple) -> DynamicArray:
        students = DynamicArray()
        for student_id, name, location, priority in records:
            students.append(Student(student_id, name, location, priority))
        return students

    def _make_rooms(self, records: tuple) -> DynamicArray:
        rooms = DynamicArray()
        for room_id, dormitory, capacity, occupied in records:
            rooms.append(Room(room_id, dormitory, capacity, occupied))
        return rooms

    def test_allocation_result_defaults(self) -> None:
        result = AllocationResult()
        self.assertTrue(result.assignments.is_empty())
        self.assertTrue(result.waiting_list.is_empty())

    def test_empty_students_and_rooms(self) -> None:
        result = allocate(DynamicArray(), DynamicArray())
        self.assertTrue(result.assignments.is_empty())
        self.assertTrue(result.waiting_list.is_empty())

    def test_empty_students_with_rooms_leaves_occupancy_unchanged(self) -> None:
        rooms = self._make_rooms((("R101", "Dorm A", 2, 0),))
        result = allocate(DynamicArray(), rooms)
        self.assertTrue(result.assignments.is_empty())
        self.assertTrue(result.waiting_list.is_empty())
        self.assertEqual(rooms.get(0).occupied, 0)

    def test_empty_rooms_puts_all_students_in_waiting_list_by_priority(self) -> None:
        students = self._make_students(
            (
                ("ST03", "C", "Loc", 50),
                ("ST01", "A", "Loc", 90),
                ("ST02", "B", "Loc", 50),
            )
        )
        result = allocate(students, DynamicArray())
        self.assertTrue(result.assignments.is_empty())
        self.assertEqual(result.waiting_list.size(), 3)
        self.assertEqual(
            [
                result.waiting_list.get(idx).student_id
                for idx in range(result.waiting_list.size())
            ],
            ["ST01", "ST02", "ST03"],
        )

    def test_zero_capacity_rooms_never_receive_students(self) -> None:
        students = self._make_students(
            (
                ("ST01", "A", "Loc", 80),
                ("ST02", "B", "Loc", 60),
            )
        )
        rooms = self._make_rooms(
            (
                ("R101", "Dorm A", 0, 0),
                ("R102", "Dorm A", 0, 0),
            )
        )
        result = allocate(students, rooms)
        self.assertTrue(result.assignments.is_empty())
        self.assertEqual(result.waiting_list.size(), 2)
        self.assertEqual(rooms.get(0).occupied, 0)
        self.assertEqual(rooms.get(1).occupied, 0)

    def test_more_students_than_beds_places_highest_priority_first(self) -> None:
        students = self._make_students(
            (
                ("ST04", "D", "Loc", 20),
                ("ST02", "B", "Loc", 70),
                ("ST01", "A", "Loc", 95),
                ("ST03", "C", "Loc", 50),
            )
        )
        rooms = self._make_rooms((("R101", "Dorm A", 2, 0),))
        result = allocate(students, rooms)

        self.assertEqual(result.assignments.size(), 2)
        self.assertEqual(result.assignments.get("ST01"), "R101")
        self.assertEqual(result.assignments.get("ST02"), "R101")
        self.assertFalse(result.assignments.contains("ST03"))
        self.assertFalse(result.assignments.contains("ST04"))
        self.assertEqual(rooms.get(0).occupied, 2)

        self.assertEqual(
            [
                result.waiting_list.get(idx).student_id
                for idx in range(result.waiting_list.size())
            ],
            ["ST03", "ST04"],
        )

    def test_priority_ties_broken_by_smaller_student_id(self) -> None:
        students = self._make_students(
            (
                ("ST10", "Ten", "Loc", 80),
                ("ST02", "Two", "Loc", 80),
                ("ST2", "StrTwo", "Loc", 80),
                ("ST01", "One", "Loc", 80),
            )
        )
        rooms = self._make_rooms((("R101", "Dorm A", 2, 0),))
        result = allocate(students, rooms)

        self.assertEqual(result.assignments.get("ST01"), "R101")
        self.assertEqual(result.assignments.get("ST02"), "R101")
        self.assertEqual(
            [
                result.waiting_list.get(idx).student_id
                for idx in range(result.waiting_list.size())
            ],
            ["ST10", "ST2"],
        )

    def test_allocate_orders_rooms_by_dormitory_then_room_id(self) -> None:
        students = self._make_students(
            (
                ("ST01", "A", "Loc", 90),
                ("ST02", "B", "Loc", 80),
                ("ST03", "C", "Loc", 70),
            )
        )
        rooms = self._make_rooms(
            (
                ("R101", "Dorm B", 1, 0),
                ("R102", "Dorm A", 1, 0),
                ("R101", "Dorm A", 1, 0),
            )
        )
        result = allocate(students, rooms)

        self.assertEqual(result.assignments.get("ST01"), "R101")
        self.assertEqual(result.assignments.get("ST02"), "R102")
        self.assertEqual(result.assignments.get("ST03"), "R101")

        # Original rooms array order is unchanged; occupied counts are updated.
        self.assertEqual(rooms.get(0).dormitory, "Dorm B")
        self.assertEqual(rooms.get(0).occupied, 1)
        self.assertEqual(rooms.get(1).room_id, "R102")
        self.assertEqual(rooms.get(1).occupied, 1)
        self.assertEqual(rooms.get(2).dormitory, "Dorm A")
        self.assertEqual(rooms.get(2).occupied, 1)

    def test_skips_already_full_room_without_exceeding_capacity(self) -> None:
        students = self._make_students((("ST01", "A", "Loc", 90),))
        rooms = self._make_rooms(
            (
                ("R101", "Dorm A", 1, 1),
                ("R102", "Dorm A", 1, 0),
            )
        )
        result = allocate(students, rooms)

        self.assertEqual(result.assignments.get("ST01"), "R102")
        self.assertEqual(rooms.get(0).occupied, 1)
        self.assertEqual(rooms.get(1).occupied, 1)

    def test_none_inputs_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            allocate(None, DynamicArray())  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            allocate(DynamicArray(), None)  # type: ignore[arg-type]

    def test_duplicate_student_id_raises_value_error(self) -> None:
        students = self._make_students(
            (
                ("ST01", "A", "Loc", 90),
                ("ST01", "A Dup", "Loc", 85),
            )
        )
        rooms = self._make_rooms((("R101", "Dorm A", 2, 0),))
        with self.assertRaises(ValueError):
            allocate(students, rooms)

    def test_sample_csv_allocation_places_21_and_waitlists_2(self) -> None:
        students = load_students("data/sample_students.csv")
        rooms = load_rooms("data/sample_rooms.csv")
        result = allocate(students, rooms)

        self.assertEqual(result.assignments.size(), 21)
        self.assertEqual(result.waiting_list.size(), 2)
        self.assertEqual(
            [
                result.waiting_list.get(idx).student_id
                for idx in range(result.waiting_list.size())
            ],
            ["UGR/9876/17", "UGR/4444/17"],
        )
        for idx in range(rooms.size()):
            room = rooms.get(idx)
            self.assertEqual(room.occupied, room.capacity)

    def test_roster_waitlist_transfer_and_cancel_promotion(self) -> None:
        students = self._make_students(
            (
                ("ST01", "A", "Loc", 90),
                ("ST02", "B", "Loc", 70),
                ("ST03", "C", "Loc", 50),
                ("ST04", "D", "Loc", 30),
            )
        )
        rooms = self._make_rooms(
            (
                ("R101", "Dorm A", 1, 0),
                ("R102", "Dorm A", 2, 0),
            )
        )
        result = allocate(students, rooms)

        self.assertEqual(get_room_roster(result, students, "R101").size(), 1)
        self.assertEqual(get_waitlist_position(result, "ST04"), 1)
        self.assertEqual(get_waitlist_position(result, "ST01"), -1)

        # Free a bed in R102 by cancelling ST02 -> ST04 gets promoted into R102.
        promoted = cancel_allocation(result, rooms, "ST02")
        self.assertIsNotNone(promoted)
        self.assertEqual(promoted.student_id, "ST04")
        self.assertEqual(result.assignments.get("ST04"), "R102")
        self.assertTrue(result.waiting_list.is_empty())

        # Free a bed in R102 without waitlist, then transfer ST01 into R102.
        self.assertIsNone(cancel_allocation(result, rooms, "ST03"))
        self.assertEqual(rooms.get(1).occupied, 1)

        transfer_student(result, rooms, "ST01", "R102")
        self.assertEqual(result.assignments.get("ST01"), "R102")
        self.assertEqual(rooms.get(0).occupied, 0)
        self.assertEqual(rooms.get(1).occupied, 2)

        with self.assertRaises(ValueError):
            transfer_student(result, rooms, "ST01", "R102")


if __name__ == "__main__":
    unittest.main()
