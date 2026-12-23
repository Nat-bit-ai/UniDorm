"""Unit tests for the custom DynamicArray data structure."""

import unittest
from structures.dynamic_array import DynamicArray


class TestDynamicArray(unittest.TestCase):
    """Test cases for DynamicArray operations, resizing, and edge cases."""

    def test_empty_array_behavior(self) -> None:
        arr = DynamicArray(initial_capacity=2)
        self.assertTrue(arr.is_empty())
        self.assertEqual(arr.size(), 0)
        with self.assertRaises(IndexError):
            arr.get(0)
        with self.assertRaises(IndexError):
            arr.remove(0)

    def test_append_get_and_resize_at_capacity(self) -> None:
        arr = DynamicArray(initial_capacity=2)
        arr.append("A")
        arr.append("B")
        self.assertFalse(arr.is_empty())
        self.assertEqual(arr.size(), 2)
        self.assertEqual(arr.get(0), "A")
        self.assertEqual(arr.get(1), "B")

        # Triggers doubling resize from capacity 2 to 4
        arr.append("C")
        arr.append("D")
        arr.append("E")
        self.assertEqual(arr.size(), 5)
        self.assertEqual(arr.get(2), "C")
        self.assertEqual(arr.get(4), "E")

    def test_insert_and_remove_in_middle(self) -> None:
        arr = DynamicArray(initial_capacity=4)
        arr.append("first")
        arr.append("third")
        arr.insert(1, "second")

        self.assertEqual(arr.size(), 3)
        self.assertEqual(arr.get(0), "first")
        self.assertEqual(arr.get(1), "second")
        self.assertEqual(arr.get(2), "third")

        removed = arr.remove(1)
        self.assertEqual(removed, "second")
        self.assertEqual(arr.size(), 2)
        self.assertEqual(arr.get(0), "first")
        self.assertEqual(arr.get(1), "third")

    def test_out_of_range_indices(self) -> None:
        arr = DynamicArray(initial_capacity=3)
        arr.append(10)
        arr.append(20)

        with self.assertRaises(IndexError):
            arr.get(-1)
        with self.assertRaises(IndexError):
            arr.get(2)
        with self.assertRaises(IndexError):
            arr.insert(-1, 5)
        with self.assertRaises(IndexError):
            arr.insert(3, 5)
        with self.assertRaises(IndexError):
            arr.remove(-1)
        with self.assertRaises(IndexError):
            arr.remove(2)


if __name__ == "__main__":
    unittest.main()
