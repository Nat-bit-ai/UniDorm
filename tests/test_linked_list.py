"""Tests for the custom issued items linked list."""

import unittest

from structures.linked_list import IssuedItem, LinkedList


def create_item(item_id, student_id=101, item_name="Pillow"):
    """Create a sample issued item record."""
    return IssuedItem(item_id, student_id, item_name)


class TestLinkedList(unittest.TestCase):
    """Unit tests for LinkedList and IssuedItem operations."""

    def test_add_item(self):
        items = LinkedList()
        item = create_item("1")

        items.add(item)

        self.assertEqual(items.size(), 1)
        self.assertEqual(items.find("1"), item)

    def test_add_multiple_items(self):
        items = LinkedList()
        first = create_item("1")
        second = create_item("2", 102, "Key")

        items.add(first)
        items.add(second)

        self.assertEqual(items.size(), 2)
        self.assertEqual(items.find("1"), first)
        self.assertEqual(items.find("2"), second)

    def test_add_duplicate_item_id(self):
        items = LinkedList()
        items.add(create_item("1"))

        with self.assertRaises(ValueError):
            items.add(create_item("1", 102, "Key"))

    def test_find_missing_item(self):
        items = LinkedList()

        self.assertIsNone(items.find("99"))

    def test_remove_item(self):
        items = LinkedList()
        item = create_item("1")
        items.add(item)

        removed = items.remove("1")

        self.assertEqual(removed, item)
        self.assertTrue(items.is_empty())

    def test_remove_head(self):
        items = LinkedList()
        first = create_item("1")
        second = create_item("2")

        items.add(first)
        items.add(second)
        items.remove("1")

        self.assertIsNone(items.find("1"))
        self.assertEqual(items.find("2"), second)
        self.assertEqual(items.size(), 1)

    def test_remove_tail(self):
        items = LinkedList()
        first = create_item("1")
        second = create_item("2")

        items.add(first)
        items.add(second)
        items.remove("2")

        self.assertIsNone(items.find("2"))
        self.assertEqual(items.find("1"), first)
        self.assertEqual(items.size(), 1)

    def test_remove_missing_item(self):
        items = LinkedList()
        items.add(create_item("1"))

        self.assertIsNone(items.remove("99"))
        self.assertEqual(items.size(), 1)

    def test_remove_from_empty_list(self):
        items = LinkedList()

        self.assertIsNone(items.remove("1"))
        self.assertTrue(items.is_empty())

    def test_remove_all_items(self):
        items = LinkedList()
        items.add(create_item("1"))
        items.add(create_item("2"))

        items.remove("1")
        items.remove("2")

        self.assertTrue(items.is_empty())
        self.assertEqual(items.size(), 0)

    def test_return_item(self):
        items = LinkedList()
        item = create_item("1")
        items.add(item)

        self.assertTrue(items.return_item("1"))
        self.assertTrue(item.returned)

    def test_return_already_returned_item(self):
        items = LinkedList()
        item = create_item("1")
        items.add(item)

        self.assertTrue(items.return_item("1"))
        self.assertFalse(items.return_item("1"))

    def test_return_missing_item(self):
        items = LinkedList()

        self.assertFalse(items.return_item("99"))

    def test_size_and_is_empty(self):
        items = LinkedList()

        self.assertEqual(items.size(), 0)
        self.assertTrue(items.is_empty())

        items.add(create_item("1"))

        self.assertEqual(items.size(), 1)
        self.assertFalse(items.is_empty())


if __name__ == "__main__":
    unittest.main()
