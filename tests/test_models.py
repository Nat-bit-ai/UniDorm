"""Unit tests for Student, Room, Dormitory, and has_higher_priority."""

import unittest
from records.models import Dormitory, Room, Student, has_higher_priority
from structures.dynamic_array import DynamicArray


class TestModelsAndPriority(unittest.TestCase):
    """Test cases for record classes and priority tie-breaking."""

    def test_student_room_and_dormitory_fields(self) -> None:
        student = Student("UGR/1001/16", "Abebe Bikila", "Bahir Dar", 85)
        self.assertEqual(student.student_id, "UGR/1001/16")
        self.assertEqual(student.name, "Abebe Bikila")
        self.assertEqual(student.location, "Bahir Dar")
        self.assertEqual(student.priority, 85)

        room = Room("R-101", "Block A", 4)
        self.assertEqual(room.room_id, "R-101")
        self.assertEqual(room.dormitory, "Block A")
        self.assertEqual(room.capacity, 4)
        self.assertEqual(room.occupied, 0)

        rooms = DynamicArray()
        rooms.append(room)
        dorm = Dormitory("North Dorm", rooms)
        self.assertEqual(dorm.name, "North Dorm")
        self.assertEqual(dorm.rooms.size(), 1)
        self.assertEqual(dorm.rooms.get(0).room_id, "R-101")

    def test_higher_priority_score_wins(self) -> None:
        high = Student("UGR/2000/16", "High", "Gondar", 90)
        low = Student("UGR/1000/16", "Low", "Addis Ababa", 40)
        self.assertTrue(has_higher_priority(high, low))
        self.assertFalse(has_higher_priority(low, high))

    def test_priority_tie_breaks_by_smaller_student_id(self) -> None:
        earlier_id = Student("UGR/1001/16", "First ID", "Hawassa", 75)
        later_id = Student("UGR/1002/16", "Second ID", "Hawassa", 75)
        self.assertTrue(has_higher_priority(earlier_id, later_id))
        self.assertFalse(has_higher_priority(later_id, earlier_id))

    def test_identical_student_returns_false(self) -> None:
        student = Student("UGR/1001/16", "Same", "Jimma", 60)
        self.assertFalse(has_higher_priority(student, student))


if __name__ == "__main__":
    unittest.main()
