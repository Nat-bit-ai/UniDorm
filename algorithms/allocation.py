"""Dormitory room allocation algorithm and result container."""

from typing import Optional

from structures.dynamic_array import DynamicArray
from structures.hash_table import HashTable


class AllocationResult:
    """Holds room assignments and the ordered waiting list after allocation."""

    def __init__(
        self,
        assignments: Optional[HashTable] = None,
        waiting_list: Optional[DynamicArray] = None,
    ) -> None:
        """Initialize an allocation result with assignments and a waiting list."""
        pass


def allocate(students: DynamicArray, rooms: DynamicArray) -> AllocationResult:
    """Allocate rooms to students by priority and return an AllocationResult."""
    pass
