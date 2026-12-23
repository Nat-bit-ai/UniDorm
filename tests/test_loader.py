"""Tests for loading student and room records from CSV files."""

import unittest
import os
import tempfile

from records.loader import load_students, load_rooms
from records.models import Student, Room
from structures.dynamic_array import DynamicArray


class TestLoader(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.temp_dir.cleanup()

    def create_csv(self, filename, content):
        path = os.path.join(self.temp_dir.name, filename)

        with open(path, "w", encoding="utf-8") as file:
            file.write(content)

        return path

    def test_load_students(self):
        path = self.create_csv(
            "students.csv",
            "student_id,name,location,priority\n"
            "UGR/1010/17,Hana Bekele,Bahir Dar,85\n"
            "UGR/1111/17,Meron Tesfaye,Gondar,90\n"
        )

        students = load_students(path)

        self.assertIsInstance(students, DynamicArray)
        self.assertEqual(students.size(), 2)

        first_student = students.get(0)

        self.assertIsInstance(first_student, Student)
        self.assertEqual(first_student.student_id, "UGR/1010/17")
        self.assertEqual(first_student.name, "Hana Bekele")
        self.assertEqual(first_student.location, "Bahir Dar")
        self.assertEqual(first_student.priority, 85)

    def test_load_rooms(self):
        path = self.create_csv(
            "rooms.csv",
            "room_id,dormitory,capacity\n"
            "R001,Female Dorm A,6\n"
            "R002,Female Dorm A,7\n"
        )

        rooms = load_rooms(path)

        self.assertIsInstance(rooms, DynamicArray)
        self.assertEqual(rooms.size(), 2)

        first_room = rooms.get(0)

        self.assertIsInstance(first_room, Room)
        self.assertEqual(first_room.room_id, "R001")
        self.assertEqual(first_room.dormitory, "Female Dorm A")
        self.assertEqual(first_room.capacity, 6)
        self.assertEqual(first_room.occupied, 0)

    def test_missing_student_file(self):
        path = os.path.join(self.temp_dir.name, "missing_students.csv")

        with self.assertRaises(FileNotFoundError):
            load_students(path)

    def test_missing_room_file(self):
        path = os.path.join(self.temp_dir.name, "missing_rooms.csv")

        with self.assertRaises(FileNotFoundError):
            load_rooms(path)

    def test_wrong_student_column_count(self):
        path = self.create_csv(
            "wrong_students.csv",
            "student_id,name,location,priority\n"
            "UGR/1010/17,Hana Bekele,Bahir Dar\n"
        )

        with self.assertRaises(ValueError):
            load_students(path)

    def test_wrong_room_column_count(self):
        path = self.create_csv(
            "wrong_rooms.csv",
            "room_id,dormitory,capacity\n"
            "R001,Female Dorm A\n"
        )

        with self.assertRaises(ValueError):
            load_rooms(path)

    def test_save_and_reload_students_and_rooms(self):
        from records.loader import save_rooms, save_students
        from records.models import Room, Student
        from structures.dynamic_array import DynamicArray

        students = DynamicArray()
        students.append(Student("UGR/1111/17", "Samuel", "Gondar", 90))
        students.append(Student("UGR/2222/17", "Daniel", "Hawassa", 70))

        rooms = DynamicArray()
        rooms.append(Room("R001", "Dorm 402", 6))
        rooms.append(Room("R002", "Dorm 402", 7))

        students_path = os.path.join(self.temp_dir.name, "saved_students.csv")
        rooms_path = os.path.join(self.temp_dir.name, "saved_rooms.csv")
        save_students(students_path, students)
        save_rooms(rooms_path, rooms)

        reloaded_students = load_students(students_path)
        reloaded_rooms = load_rooms(rooms_path)

        self.assertEqual(reloaded_students.size(), 2)
        self.assertEqual(reloaded_students.get(0).student_id, "UGR/1111/17")
        self.assertEqual(reloaded_students.get(1).priority, 70)
        self.assertEqual(reloaded_rooms.size(), 2)
        self.assertEqual(reloaded_rooms.get(0).room_id, "R001")
        self.assertEqual(reloaded_rooms.get(1).capacity, 7)


if __name__ == "__main__":
    unittest.main()
