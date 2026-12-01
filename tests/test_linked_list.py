
"""Tests for the custom issued items linked list."""

import pytest

from structures.linked_list import LinkedList, IssuedItem


def create_item(item_id, student_id=101, item_name="Pillow"):
    """Create a sample issued item record."""
    return IssuedItem(item_id, student_id, item_name)


def test_add_item():
    items = LinkedList()
    item = create_item("1")

    items.add(item)

    assert items.size() == 1
    assert items.find("1") == item


def test_add_multiple_items():
    items = LinkedList()
    first = create_item("1")
    second = create_item("2", 102, "Key")

    items.add(first)
    items.add(second)

    assert items.size() == 2
    assert items.find("1") == first
    assert items.find("2") == second


def test_add_duplicate_item_id():
    items = LinkedList()
    items.add(create_item("1"))

    with pytest.raises(ValueError):
        items.add(create_item("1", 102, "Key"))


def test_find_missing_item():
    items = LinkedList()

    assert items.find("99") is None


def test_remove_item():
    items = LinkedList()
    item = create_item("1")
    items.add(item)

    removed = items.remove("1")

    assert removed == item
    assert items.is_empty()


def test_remove_head():
    items = LinkedList()
    first = create_item("1")
    second = create_item("2")

    items.add(first)
    items.add(second)
    items.remove("1")

    assert items.find("1") is None
    assert items.find("2") == second
    assert items.size() == 1


def test_remove_tail():
    items = LinkedList()
    first = create_item("1")
    second = create_item("2")

    items.add(first)
    items.add(second)
    items.remove("2")

    assert items.find("2") is None
    assert items.find("1") == first
    assert items.size() == 1


def test_remove_missing_item():
    items = LinkedList()
    items.add(create_item("1"))

    assert items.remove("99") is None
    assert items.size() == 1


def test_remove_from_empty_list():
    items = LinkedList()

    assert items.remove("1") is None
    assert items.is_empty()


def test_remove_all_items():
    items = LinkedList()
    items.add(create_item("1"))
    items.add(create_item("2"))

    items.remove("1")
    items.remove("2")

    assert items.is_empty()
    assert items.size() == 0


def test_return_item():
    items = LinkedList()
    item = create_item("1")
    items.add(item)

    assert items.return_item("1") is True
    assert item.returned is True


def test_return_already_returned_item():
    items = LinkedList()
    item = create_item("1")
    items.add(item)

    assert items.return_item("1") is True
    assert items.return_item("1") is False


def test_return_missing_item():
    items = LinkedList()

    assert items.return_item("99") is False


def test_size_and_is_empty():
    items = LinkedList()

    assert items.size() == 0
    assert items.is_empty() is True

    items.add(create_item("1"))

    assert items.size() == 1
    assert items.is_empty() is False
