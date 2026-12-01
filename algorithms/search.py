"""Custom searching algorithms."""

from typing import Any, Callable, Optional

from structures.dynamic_array import DynamicArray


def linear_search(
    items: DynamicArray,
    target: Any,
    key: Optional[Callable[[Any], Any]] = None,
) -> int:
    """Search for target sequentially and return its index, or -1 if not found."""
    pass


def binary_search(
    items: DynamicArray,
    target: Any,
    key: Optional[Callable[[Any], Any]] = None,
) -> int:
    """Search a sorted DynamicArray for target and return its index, or -1 if not found."""
    pass
