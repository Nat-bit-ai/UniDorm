"""Load student and room records from CSV files."""

from structures.dynamic_array import DynamicArray
from records.models import Student, Room


def load_students(path: str) -> DynamicArray:
    """Load student records from a CSV file."""
    students = DynamicArray()

    with open(path, "r", encoding="utf-8") as file:
        file.readline()  # Skip the header row.

        for line_number, line in enumerate(file, start=2):
            line = line.strip()

            if not line:
                continue

            values = line.split(",")

            if len(values) != 4:
                raise ValueError(
                    f"Invalid student data at line {line_number}."
                )

            student_id, name, location, priority = values

            student = Student(
                student_id,
                name,
                location,
                int(priority)
            )

            students.append(student)

    return students


def load_rooms(path: str) -> DynamicArray:
    """Load room records from a CSV file."""
    rooms = DynamicArray()

    with open(path, "r", encoding="utf-8") as file:
        file.readline()  # Skip the header row.

        for line_number, line in enumerate(file, start=2):
            line = line.strip()

            if not line:
                continue

            values = line.split(",")

            if len(values) != 3:
                raise ValueError(
                    f"Invalid room data at line {line_number}."
                )

            room_id, dormitory, capacity = values

            room = Room(
                room_id,
                dormitory,
                int(capacity)
            )

            rooms.append(room)

    return rooms


def save_students(path: str, students: DynamicArray) -> None:
    """Save student records from a DynamicArray to a CSV file."""
    with open(path, "w", encoding="utf-8") as file:
        file.write("student_id,name,location,priority\n")
        for index in range(students.size()):
            student = students.get(index)
            file.write(
                f"{student.student_id},{student.name},"
                f"{student.location},{student.priority}\n"
            )


def save_rooms(path: str, rooms: DynamicArray) -> None:
    """Save room records from a DynamicArray to a CSV file."""
    with open(path, "w", encoding="utf-8") as file:
        file.write("room_id,dormitory,capacity\n")
        for index in range(rooms.size()):
            room = rooms.get(index)
            file.write(f"{room.room_id},{room.dormitory},{room.capacity}\n")