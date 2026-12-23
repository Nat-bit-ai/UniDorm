# Core data models and priority comparison for UniDorm.

from typing import Any, Optional

from structures.dynamic_array import DynamicArray


class Student:
    # Represents a student requesting dormitory placement.

    def __init__(
        self,
        student_id: str,
        name: str,
        location: str,
        priority: int,
    ) -> None:
        # Initialize a student record.
        self.student_id = student_id
        self.name = name
        self.location = location
        self.priority = priority


class Room:
    # Represents a dormitory room with capacity and current occupancy.

    def __init__(
        self,
        room_id: str,
        dormitory: str,
        capacity: int,
        occupied: int = 0,
    ) -> None:
        # Initialize a room record.
        self.room_id = room_id
        self.dormitory = dormitory
        self.capacity = capacity
        self.occupied = occupied


class Dormitory:
    # Represents a dormitory building holding a collection of rooms.

    def __init__(self, name: str, rooms: Optional[Any] = None) -> None:
        # Initialize a dormitory record.
        self.name = name
        self.rooms = rooms if rooms is not None else DynamicArray()


def has_higher_priority(a: Student, b: Student) -> bool:
    # Return True if student a must be served before student b.
    if a.priority != b.priority:
        return a.priority > b.priority
    return a.student_id < b.student_id


def find_student_index(students: DynamicArray, student_id: str) -> int:
    """Return the index of the matching student_id in students, or -1."""
    for index in range(students.size()):
        if students.get(index).student_id == student_id:
            return index
    return -1


def update_student(
    students: DynamicArray,
    student_id: str,
    name: Optional[str] = None,
    location: Optional[str] = None,
    priority: Optional[int] = None,
) -> Student:
    """Update fields of an existing Student record and return it."""
    index = find_student_index(students, student_id)
    if index == -1:
        raise ValueError(f"Student not found: {student_id}")
    if priority is not None and (priority < 0 or priority > 100):
        raise ValueError("priority must be between 0 and 100")

    student = students.get(index)
    if name is not None:
        student.name = name
    if location is not None:
        student.location = location
    if priority is not None:
        student.priority = priority
    return student


def delete_student(students: DynamicArray, student_id: str) -> Student:
    """Delete and return the Student with the given student_id."""
    index = find_student_index(students, student_id)
    if index == -1:
        raise ValueError(f"Student not found: {student_id}")
    return students.remove(index)


def find_room_index(rooms: DynamicArray, room_id: str) -> int:
    """Return the index of the matching room_id in rooms, or -1."""
    for index in range(rooms.size()):
        if rooms.get(index).room_id == room_id:
            return index
    return -1


def update_room(
    rooms: DynamicArray,
    room_id: str,
    dormitory: Optional[str] = None,
    capacity: Optional[int] = None,
) -> Room:
    """Update dormitory or capacity of an existing Room record and return it."""
    index = find_room_index(rooms, room_id)
    if index == -1:
        raise ValueError(f"Room not found: {room_id}")

    room = rooms.get(index)
    if capacity is not None:
        if capacity < 0:
            raise ValueError("capacity cannot be negative")
        if capacity < room.occupied:
            raise ValueError("capacity cannot be less than occupied beds")
        room.capacity = capacity
    if dormitory is not None:
        room.dormitory = dormitory
    return room


def delete_room(rooms: DynamicArray, room_id: str) -> Room:
    """Delete and return an unoccupied Room with the given room_id."""
    index = find_room_index(rooms, room_id)
    if index == -1:
        raise ValueError(f"Room not found: {room_id}")
    room = rooms.get(index)
    if room.occupied > 0:
        raise ValueError(f"Cannot delete occupied room: {room_id}")
    return rooms.remove(index)


def find_dormitory_index(dormitories: DynamicArray, name: str) -> int:
    """Return the index of the matching dormitory name, or -1."""
    for index in range(dormitories.size()):
        if dormitories.get(index).name == name:
            return index
    return -1


def create_dormitory(dormitories: DynamicArray, name: str) -> Dormitory:
    """Create and append a new Dormitory if name is valid and unique."""
    if not name or not name.strip():
        raise ValueError("Dormitory name cannot be empty")
    if find_dormitory_index(dormitories, name) != -1:
        raise ValueError(f"Dormitory already exists: {name}")
    dorm = Dormitory(name)
    dormitories.append(dorm)
    return dorm


def update_dormitory(
    dormitories: DynamicArray,
    old_name: str,
    new_name: str,
) -> Dormitory:
    """Rename a Dormitory and update its rooms' dormitory attribute."""
    if not new_name or not new_name.strip():
        raise ValueError("New dormitory name cannot be empty")
    index = find_dormitory_index(dormitories, old_name)
    if index == -1:
        raise ValueError(f"Dormitory not found: {old_name}")
    if old_name != new_name and find_dormitory_index(dormitories, new_name) != -1:
        raise ValueError(f"Dormitory already exists: {new_name}")

    dorm = dormitories.get(index)
    dorm.name = new_name
    for room_idx in range(dorm.rooms.size()):
        dorm.rooms.get(room_idx).dormitory = new_name
    return dorm


def delete_dormitory(dormitories: DynamicArray, name: str) -> Dormitory:
    """Delete and return a Dormitory if none of its rooms are occupied."""
    index = find_dormitory_index(dormitories, name)
    if index == -1:
        raise ValueError(f"Dormitory not found: {name}")
    dorm = dormitories.get(index)
    for room_idx in range(dorm.rooms.size()):
        if dorm.rooms.get(room_idx).occupied > 0:
            raise ValueError(f"Cannot delete dormitory with occupied rooms: {name}")
    return dormitories.remove(index)


def add_room_to_dormitory(
    dormitories: DynamicArray,
    name: str,
    room: Room,
) -> None:
    """Add a Room to the named Dormitory, syncing room.dormitory."""
    index = find_dormitory_index(dormitories, name)
    if index == -1:
        raise ValueError(f"Dormitory not found: {name}")
    dorm = dormitories.get(index)
    if find_room_index(dorm.rooms, room.room_id) != -1:
        raise ValueError(f"Room {room.room_id} already in dormitory {name}")
    room.dormitory = dorm.name
    dorm.rooms.append(room)


def remove_room_from_dormitory(
    dormitories: DynamicArray,
    name: str,
    room_id: str,
) -> Room:
    """Remove and return an unoccupied Room from the named Dormitory."""
    index = find_dormitory_index(dormitories, name)
    if index == -1:
        raise ValueError(f"Dormitory not found: {name}")
    dorm = dormitories.get(index)
    return delete_room(dorm.rooms, room_id)
