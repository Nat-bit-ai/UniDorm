"""Core data models and priority comparison for UniDorm."""

from typing import Any, Optional


class Student:
    """Represents a student requesting dormitory placement."""

    def __init__(
        self,
        student_id: str,
        name: str,
        location: str,
        priority: int,
    ) -> None:
        """Initialize a student record."""
        pass


class Room:
    """Represents a dormitory room with capacity and current occupancy."""

    def __init__(
        self,
        room_id: str,
        dormitory: str,
        capacity: int,
        occupied: int = 0,
    ) -> None:
        """Initialize a room record."""
        pass


class Dormitory:
    """Represents a dormitory building holding a collection of rooms."""

    def __init__(self, name: str, rooms: Optional[Any] = None) -> None:
        """Initialize a dormitory record."""
        pass


def has_higher_priority(a: Student, b: Student) -> bool:
    """Return True if student a must be served before student b."""
    pass
