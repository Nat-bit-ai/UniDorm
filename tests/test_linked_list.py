"""Unit tests for the custom LinkedList structure."""

import unittest

from structures.linked_list import LinkedList


class _SampleRecord:
    """Helper record matching on key to test equality-based find and remove."""

    def __init__(self, key: str, value: str) -> None:
        self.key = key
        self.value = value

    def __eq__(self, other: object) -> bool:
        return isinstance(other, _SampleRecord) and self.key == other.key


class TestLinkedList(unittest.TestCase):
    """Tests for LinkedList operations and edge cases."""

    def test_empty_list_initial_state(self) -> None:
        items = LinkedList()

        self.assertTrue(items.is_empty())
        self.assertEqual(items.size(), 0)
        self.assertIsNone(items.find("key"))
        self.assertIsNone(items.remove("key"))

    def test_add_and_find_items(self) -> None:
        items = LinkedList()
        items.add("pillow")
        items.add("blanket")

        self.assertFalse(items.is_empty())
        self.assertEqual(items.size(), 2)
        self.assertEqual(items.find("pillow"), "pillow")
        self.assertEqual(items.find("blanket"), "blanket")
        self.assertIsNone(items.find("missing"))

    def test_remove_only_item_and_readd(self) -> None:
        items = LinkedList()
        items.add("key")

        self.assertEqual(items.remove("key"), "key")
        self.assertTrue(items.is_empty())
        self.assertEqual(items.size(), 0)
        self.assertIsNone(items.find("key"))

        items.add("lamp")
        self.assertEqual(items.size(), 1)
        self.assertEqual(items.find("lamp"), "lamp")

    def test_remove_head_node(self) -> None:
        items = LinkedList()
        items.add("first")
        items.add("second")
        items.add("third")

        self.assertEqual(items.remove("first"), "first")
        self.assertIsNone(items.find("first"))
        self.assertEqual(items.find("second"), "second")
        self.assertEqual(items.find("third"), "third")
        self.assertEqual(items.size(), 2)

    def test_remove_middle_node(self) -> None:
        items = LinkedList()
        items.add("first")
        items.add("second")
        items.add("third")

        self.assertEqual(items.remove("second"), "second")
        self.assertIsNone(items.find("second"))
        self.assertEqual(items.find("first"), "first")
        self.assertEqual(items.find("third"), "third")
        self.assertEqual(items.size(), 2)

    def test_remove_tail_node_and_append_after(self) -> None:
        items = LinkedList()
        items.add("first")
        items.add("second")

        self.assertEqual(items.remove("second"), "second")
        self.assertIsNone(items.find("second"))
        self.assertEqual(items.find("first"), "first")
        self.assertEqual(items.size(), 1)

        items.add("third")
        self.assertEqual(items.size(), 2)
        self.assertEqual(items.find("third"), "third")

    def test_remove_missing_node(self) -> None:
        items = LinkedList()
        items.add("first")

        self.assertIsNone(items.remove("missing"))
        self.assertEqual(items.size(), 1)
        self.assertEqual(items.find("first"), "first")

    def test_double_remove_returns_none_second_time(self) -> None:
        items = LinkedList()
        items.add("key")

        self.assertEqual(items.remove("key"), "key")
        self.assertIsNone(items.remove("key"))
        self.assertTrue(items.is_empty())
        self.assertEqual(items.size(), 0)

    def test_find_and_remove_by_equality(self) -> None:
        items = LinkedList()
        stored = _SampleRecord("UGR/1001/17:Pillow", "qty=2")
        items.add(stored)

        probe = _SampleRecord("UGR/1001/17:Pillow", "probe")
        found = items.find(probe)
        self.assertIs(found, stored)

        removed = items.remove(probe)
        self.assertIs(removed, stored)
        self.assertTrue(items.is_empty())

    def test_to_dynamic_array(self) -> None:
        items = LinkedList()
        self.assertTrue(items.to_dynamic_array().is_empty())

        items.add("a")
        items.add("b")
        items.add("c")
        arr = items.to_dynamic_array()
        self.assertEqual([arr.get(i) for i in range(arr.size())], ["a", "b", "c"])


if __name__ == "__main__":
    unittest.main()
