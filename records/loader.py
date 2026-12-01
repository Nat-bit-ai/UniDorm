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