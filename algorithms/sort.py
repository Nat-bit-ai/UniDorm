"""Custom sorting algorithms."""

from typing import Any, Callable, Optional

from structures.dynamic_array import DynamicArray


def merge_sort(
    items: DynamicArray,
    key: Optional[Callable[[Any], Any]] = None,
    reverse: bool = False,
) -> DynamicArray:
    """Return a new sorted DynamicArray using merge sort."""
    pass
