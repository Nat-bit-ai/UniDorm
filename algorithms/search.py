"""Custom searching algorithms (linear search and binary search)."""

from typing import Any, Callable, Optional

from structures.dynamic_array import DynamicArray


def _key_of(item: Any, key: Optional[Callable[[Any], Any]]) -> Any:
    """Return the value to compare for item: key(item), or item itself if key is None."""
    if key is None:
        return item
    return key(item)


def linear_search(
    items: DynamicArray,
    target: Any,
    key: Optional[Callable[[Any], Any]] = None,
) -> int:
    """Search for target sequentially and return its index, or -1 if not found.

    Works on unsorted input. If several items match, the first index is returned.
    Time O(n), extra space O(1).
    """
    count = items.size()
    index = 0
    while index < count:
        if _key_of(items.get(index), key) == target:
            return index
        index += 1
    return -1


def binary_search(
    items: DynamicArray,
    target: Any,
    key: Optional[Callable[[Any], Any]] = None,
) -> int:
    """Search a sorted DynamicArray for target and return its index, or -1 if not found.

    items must already be sorted in ascending order by key (or by the items
    themselves when key is None); the order is not checked, because checking
    would cost O(n) and defeat the purpose. If several items match, the
    leftmost matching index is returned, so the result is the same every run.
    Time O(log n), extra space O(1).
    """
    low = 0
    high = items.size() - 1
    found = -1
    while low <= high:
        middle = low + (high - low) // 2
        current = _key_of(items.get(middle), key)
        if current == target:
            found = middle
            high = middle - 1  # keep looking to the left for the first match
        elif current < target:
            low = middle + 1
        else:
            high = middle - 1
    return found
