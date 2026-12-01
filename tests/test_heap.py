"""Tests for MaxHeap."""

import unittest
from unittest.mock import patch

from structures.max_heap import MaxHeap

USE_FAKES = True  # set to False once records/models.py is merged into dev


class FakeStudent:
    def __init__(self, student_id, priority):
        self.student_id = student_id
        self.priority = priority


def fake_has_higher_priority(a, b):
    if a.priority != b.priority:
        return a.priority > b.priority
    return a.student_id < b.student_id


class TestMaxHeap(unittest.TestCase):
    def setUp(self):
        if USE_FAKES:
            patcher = patch(
                "structures.max_heap.has_higher_priority", fake_has_higher_priority
            )
            patcher.start()
            self.addCleanup(patcher.stop)
        self.heap = MaxHeap()

    def test_new_heap_is_empty(self):
        self.assertTrue(self.heap.is_empty())
        self.assertEqual(self.heap.size(), 0)

    def test_pop_empty_raises(self):
        with self.assertRaises(IndexError):
            self.heap.pop()

    def test_peek_empty_raises(self):
        with self.assertRaises(IndexError):
            self.heap.peek()

    def test_single_element(self):
        self.heap.push(FakeStudent("S1", 10))
        self.assertEqual(self.heap.peek().student_id, "S1")
        self.assertEqual(self.heap.pop().student_id, "S1")
        self.assertTrue(self.heap.is_empty())

    def test_peek_does_not_remove(self):
        self.heap.push(FakeStudent("S1", 10))
        self.heap.peek()
        self.assertEqual(self.heap.size(), 1)

    def test_highest_priority_first(self):
        for student_id, priority in (("S1", 30), ("S2", 90), ("S3", 60)):
            self.heap.push(FakeStudent(student_id, priority))
        order = [self.heap.pop().student_id for _ in range(3)]
        self.assertEqual(order, ["S2", "S3", "S1"])

    def test_equal_priorities_break_by_student_id(self):
        for student_id in ("S3", "S1", "S2"):
            self.heap.push(FakeStudent(student_id, 50))
        order = [self.heap.pop().student_id for _ in range(3)]
        self.assertEqual(order, ["S1", "S2", "S3"])

    def test_resize_past_initial_capacity(self):
        heap = MaxHeap(2)
        for number in range(20):
            heap.push(FakeStudent(f"S{number:02d}", number))
        self.assertEqual(heap.size(), 20)
        self.assertEqual(heap.pop().student_id, "S19")

    def test_pops_come_out_in_sorted_order(self):
        priorities = [5, 99, 42, 7, 63, 1, 88, 42]
        for number, priority in enumerate(priorities):
            self.heap.push(FakeStudent(f"S{number}", priority))
        popped = [self.heap.pop().priority for _ in range(len(priorities))]
        self.assertEqual(popped, sorted(priorities, reverse=True))

    def test_push_after_emptying(self):
        self.heap.push(FakeStudent("S1", 1))
        self.heap.pop()
        self.heap.push(FakeStudent("S2", 2))
        self.assertEqual(self.heap.pop().student_id, "S2")

    def test_push_none_raises(self):
        with self.assertRaises(ValueError):
            self.heap.push(None)

    def test_invalid_capacity_raises(self):
        with self.assertRaises(ValueError):
            MaxHeap(0)


if __name__ == "__main__":
    unittest.main()