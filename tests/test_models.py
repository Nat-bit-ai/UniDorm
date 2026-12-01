# Unit tests for core records models and priority comparison.

import unittest
from records.models import Dormitory, Room, Student, has_higher_priority


class TestRecordsModels(unittest.TestCase):
    # Test cases for Student, Room, Dormitory, and has_higher_priority.

    def test_student_initialization(self) -> None:
        # Verify Student attributes are stored accurately.
        student = Student("S001", "Abebe Bikila", "Addis Ababa", 3)
        self.assertEqual(student.student_id, "S001")
        self.assertEqual(student.name, "Abebe Bikila")
        self.assertEqual(student.location, "Addis Ababa")
        self.assertEqual(student.priority, 3)

    def test_room_initialization_default_and_custom_occupied(self) -> None:
        # Verify default occupied count is 0 and custom occupied count works.
        room_default = Room("R101", "Block A", 4)
        self.assertEqual(room_default.room_id, "R101")
        self.assertEqual(room_default.dormitory, "Block A")
        self.assertEqual(room_default.capacity, 4)
        self.assertEqual(room_default.occupied, 0)

        room_custom = Room("R102", "Block A", 2, occupied=2)
        self.assertEqual(room_custom.occupied, 2)

    def test_dormitory_initialization(self) -> None:
        # Verify Dormitory stores name and room collection.
        rooms = [Room("R101", "Block A", 4), Room("R102", "Block A", 2)]
        dorm = Dormitory("Block A", rooms=rooms)
        self.assertEqual(dorm.name, "Block A")
        self.assertEqual(len(dorm.rooms), 2)

    def test_has_higher_priority_and_tie_breaker(self) -> None:
        # Higher priority value comes first.
        high_prio = Student("S010", "High", "Dire Dawa", 5)
        low_prio = Student("S001", "Low", "Hawassa", 2)
        self.assertTrue(has_higher_priority(high_prio, low_prio))
        self.assertFalse(has_higher_priority(low_prio, high_prio))

        # Tie on priority: smaller student_id comes first.
        tie_earlier_id = Student("S002", "Second", "Bahir Dar", 4)
        tie_later_id = Student("S009", "Ninth", "Gondar", 4)
        self.assertTrue(has_higher_priority(tie_earlier_id, tie_later_id))
        self.assertFalse(has_higher_priority(tie_later_id, tie_earlier_id))


if __name__ == "__main__":
    unittest.main()
