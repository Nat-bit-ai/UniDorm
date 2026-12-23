"""Custom sorting algorithms (merge sort)."""

from typing import Any, Callable, Optional

from records.models import Student, has_higher_priority
from structures.dynamic_array import DynamicArray


def _all_students(items: DynamicArray) -> bool:
    """Return True if items is non-empty and every element is a Student."""
    count = items.size()
    if count == 0:
        return False
    index = 0
    while index < count:
        if not isinstance(items.get(index), Student):
            return False
        index += 1
    return True


def _merge(
    left: DynamicArray,
    right: DynamicArray,
    goes_first: Callable[[Any, Any], bool],
) -> DynamicArray:
    """Merge two sorted arrays into a new sorted array.

    goes_first(a, b) must be True only when a has to come strictly before b.
    On a tie the left item is taken, which keeps the sort stable.
    """
    total = left.size() + right.size()
    merged = DynamicArray(total) if total > 0 else DynamicArray()
    left_index = 0
    right_index = 0
    while left_index < left.size() and right_index < right.size():
        left_item = left.get(left_index)
        right_item = right.get(right_index)
        if goes_first(right_item, left_item):
            merged.append(right_item)
            right_index += 1
        else:
            merged.append(left_item)
            left_index += 1
    while left_index < left.size():
        merged.append(left.get(left_index))
        left_index += 1
    while right_index < right.size():
        merged.append(right.get(right_index))
        right_index += 1
    return merged


def _sort_range(
    items: DynamicArray,
    low: int,
    high: int,
    goes_first: Callable[[Any, Any], bool],
) -> DynamicArray:
    """Return a new sorted array holding items[low:high] (high is exclusive)."""
    if high - low <= 1:
        single = DynamicArray()
        if high - low == 1:
            single.append(items.get(low))
        return single
    middle = (low + high) // 2
    left = _sort_range(items, low, middle, goes_first)
    right = _sort_range(items, middle, high, goes_first)
    return _merge(left, right, goes_first)


def merge_sort(
    items: DynamicArray,
    key: Optional[Callable[[Any], Any]] = None,
    reverse: bool = False,
) -> DynamicArray:
    """Return a new sorted DynamicArray using merge sort; items is not changed.

    - Students: if every element is a Student, the order is always
      has_higher_priority (higher priority first, ties by smaller student_id),
      and key and reverse are ignored.
    - Anything else: ascending by key(item) (or by the item itself if key is
      None); descending when reverse is True. The sort is stable.

    Time O(n log n) in every case, extra space O(n).
    """
    if _all_students(items):
        goes_first: Callable[[Any, Any], bool] = has_higher_priority
    else:

        def goes_first(first: Any, second: Any) -> bool:
            first_value = first if key is None else key(first)
            second_value = second if key is None else key(second)
            if reverse:
                return first_value > second_value
            return first_value < second_value

    return _sort_range(items, 0, items.size(), goes_first)
