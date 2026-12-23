# Unit tests for core records models and priority comparison.

import unittest
from records.models import (
    Dormitory,
    Room,
    Student,
    add_room_to_dormitory,
    create_dormitory,
    delete_dormitory,
    delete_room,
    delete_student,
    has_higher_priority,
    remove_room_from_dormitory,
    update_dormitory,
    update_room,
    update_student,
)
from structures.dynamic_array import DynamicArray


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

    def test_update_and_delete_student(self) -> None:
        students = DynamicArray()
        students.append(Student("S001", "Abebe", "Adama", 60))

        updated = update_student(students, "S001", name="Abebe B.", priority=85)
        self.assertEqual(updated.name, "Abebe B.")
        self.assertEqual(updated.location, "Adama")
        self.assertEqual(updated.priority, 85)

        with self.assertRaises(ValueError):
            update_student(students, "S001", priority=150)
        with self.assertRaises(ValueError):
            update_student(students, "MISSING", name="X")

        removed = delete_student(students, "S001")
        self.assertEqual(removed.student_id, "S001")
        self.assertTrue(students.is_empty())
        with self.assertRaises(ValueError):
            delete_student(students, "S001")

    def test_update_and_delete_room(self) -> None:
        rooms = DynamicArray()
        rooms.append(Room("R101", "Block A", 4, occupied=2))
        rooms.append(Room("R102", "Block A", 3, occupied=0))

        updated = update_room(rooms, "R101", dormitory="Block B", capacity=5)
        self.assertEqual(updated.dormitory, "Block B")
        self.assertEqual(updated.capacity, 5)

        with self.assertRaises(ValueError):
            update_room(rooms, "R101", capacity=1)
        with self.assertRaises(ValueError):
            delete_room(rooms, "R101")

        removed = delete_room(rooms, "R102")
        self.assertEqual(removed.room_id, "R102")
        self.assertEqual(rooms.size(), 1)
        with self.assertRaises(ValueError):
            delete_room(rooms, "R102")

    def test_dormitory_crud(self) -> None:
        dormitories = DynamicArray()
        dorm = create_dormitory(dormitories, "Dorm 402")
        self.assertEqual(dorm.name, "Dorm 402")
        self.assertEqual(dormitories.size(), 1)

        with self.assertRaises(ValueError):
            create_dormitory(dormitories, "Dorm 402")

        room = Room("R101", "Other", 4, occupied=0)
        add_room_to_dormitory(dormitories, "Dorm 402", room)
        self.assertEqual(room.dormitory, "Dorm 402")
        self.assertEqual(dorm.rooms.size(), 1)

        update_dormitory(dormitories, "Dorm 402", "Dorm 403")
        self.assertEqual(dorm.name, "Dorm 403")
        self.assertEqual(room.dormitory, "Dorm 403")

        room.occupied = 1
        with self.assertRaises(ValueError):
            delete_dormitory(dormitories, "Dorm 403")
        room.occupied = 0

        removed_room = remove_room_from_dormitory(dormitories, "Dorm 403", "R101")
        self.assertEqual(removed_room.room_id, "R101")
        deleted_dorm = delete_dormitory(dormitories, "Dorm 403")
        self.assertEqual(deleted_dorm.name, "Dorm 403")
        self.assertTrue(dormitories.is_empty())


if __name__ == "__main__":
    unittest.main()
