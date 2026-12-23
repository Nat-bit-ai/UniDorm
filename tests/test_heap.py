"""Unit tests for the custom MaxHeap priority queue."""

import unittest

from records.models import Student
from structures.max_heap import MaxHeap


class TestMaxHeap(unittest.TestCase):
    """Tests for MaxHeap operations and priority ordering edge cases."""

    def make_student(self, student_id: str, priority: int) -> Student:
        return Student(student_id, "Test Student", "Test Location", priority)

    def setUp(self) -> None:
        self.heap = MaxHeap()

    def test_empty_heap(self) -> None:
        self.assertTrue(self.heap.is_empty())
        self.assertEqual(self.heap.size(), 0)

    def test_peek_empty_raises(self) -> None:
        with self.assertRaises(IndexError):
            self.heap.peek()

    def test_pop_empty_raises(self) -> None:
        with self.assertRaises(IndexError):
            self.heap.pop()

    def test_single_item(self) -> None:
        student = self.make_student("ST001", 70)
        self.heap.push(student)
        self.assertIs(self.heap.peek(), student)
        self.assertIs(self.heap.pop(), student)
        self.assertTrue(self.heap.is_empty())
        self.assertEqual(self.heap.size(), 0)

    def test_priority_order(self) -> None:
        for student in (
            self.make_student("ST001", 40),
            self.make_student("ST002", 90),
            self.make_student("ST003", 65),
        ):
            self.heap.push(student)

        ordered_ids = [self.heap.pop().student_id for _ in range(3)]
        self.assertEqual(ordered_ids, ["ST002", "ST003", "ST001"])

    def test_equal_priority_tie_breaking(self) -> None:
        for student in (
            self.make_student("ST10", 80),
            self.make_student("ST2", 80),
            self.make_student("ST01", 80),
        ):
            self.heap.push(student)

        ordered_ids = [self.heap.pop().student_id for _ in range(3)]
        self.assertEqual(ordered_ids, ["ST01", "ST10", "ST2"])

    def test_peek_does_not_remove(self) -> None:
        student = self.make_student("ST001", 85)
        self.heap.push(student)
        self.assertIs(self.heap.peek(), student)
        self.assertEqual(self.heap.size(), 1)

    def test_size_updates(self) -> None:
        self.heap.push(self.make_student("ST001", 10))
        self.heap.push(self.make_student("ST002", 20))
        self.assertEqual(self.heap.size(), 2)
        self.heap.pop()
        self.assertEqual(self.heap.size(), 1)

    def test_backing_array_resizes(self) -> None:
        for num in range(10):
            self.heap.push(self.make_student(f"ST{num:03}", num))
        self.assertEqual(self.heap.size(), 10)
        self.assertGreaterEqual(self.heap._capacity, 10)

    def test_all_items_remove_in_order(self) -> None:
        students = (
            self.make_student("ST005", 50),
            self.make_student("ST003", 70),
            self.make_student("ST002", 70),
            self.make_student("ST001", 90),
            self.make_student("ST004", 20),
        )
        for student in students:
            self.heap.push(student)

        actual = [
            (popped.priority, popped.student_id)
            for popped in (self.heap.pop() for _ in range(5))
        ]
        self.assertEqual(
            actual,
            [
                (90, "ST001"),
                (70, "ST002"),
                (70, "ST003"),
                (50, "ST005"),
                (20, "ST004"),
            ],
        )

    def test_push_after_emptying(self) -> None:
        self.heap.push(self.make_student("ST001", 50))
        self.assertEqual(self.heap.pop().student_id, "ST001")
        self.assertTrue(self.heap.is_empty())

        self.heap.push(self.make_student("ST002", 30))
        self.heap.push(self.make_student("ST003", 80))
        self.assertEqual(self.heap.peek().student_id, "ST003")
        self.assertEqual(self.heap.size(), 2)

    def test_push_none_raises(self) -> None:
        with self.assertRaises(ValueError):
            self.heap.push(None)

    def test_invalid_capacity(self) -> None:
        with self.assertRaises(ValueError):
            MaxHeap(0)


if __name__ == "__main__":
    unittest.main()