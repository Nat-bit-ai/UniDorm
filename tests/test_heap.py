"""Tests for UniDorm MaxHeap using the real shared records implementation."""

import unittest
from records.models import Student, has_higher_priority
from structures.max_heap import MaxHeap


class TestMaxHeap(unittest.TestCase):
    def make_student(self, student_id, priority):
        return Student(student_id, "Test Student", "Test Location", priority)

    def setUp(self):
        self.heap = MaxHeap()

    def test_empty_heap(self):
        self.assertTrue(self.heap.is_empty())
        self.assertEqual(self.heap.size(), 0)

    def test_peek_empty_raises(self):
        with self.assertRaises(IndexError):
            self.heap.peek()

    def test_pop_empty_raises(self):
        with self.assertRaises(IndexError):
            self.heap.pop()

    def test_single_item(self):
        student = self.make_student("ST001", 70)
        self.heap.push(student)
        self.assertIs(self.heap.peek(), student)
        self.assertIs(self.heap.pop(), student)
        self.assertTrue(self.heap.is_empty())

    def test_priority_order(self):
        for s in [self.make_student("ST001", 40),
                  self.make_student("ST002", 90),
                  self.make_student("ST003", 65)]:
            self.heap.push(s)
        self.assertEqual([self.heap.pop().student_id for _ in range(3)],
                         ["ST002", "ST003", "ST001"])

    def test_equal_priority_tie_breaking(self):
        for s in [self.make_student("ST10", 80),
                  self.make_student("ST2", 80),
                  self.make_student("ST01", 80)]:
            self.heap.push(s)
        self.assertEqual([self.heap.pop().student_id for _ in range(3)],
                         ["ST01", "ST10", "ST2"])

    def test_peek_does_not_remove(self):
        student = self.make_student("ST001", 85)
        self.heap.push(student)
        self.assertIs(self.heap.peek(), student)
        self.assertEqual(self.heap.size(), 1)

    def test_size_updates(self):
        self.heap.push(self.make_student("ST001", 10))
        self.heap.push(self.make_student("ST002", 20))
        self.assertEqual(self.heap.size(), 2)
        self.heap.pop()
        self.assertEqual(self.heap.size(), 1)

    def test_backing_array_resizes(self):
        for n in range(10):
            self.heap.push(self.make_student(f"ST{n:03}", n))
        self.assertEqual(self.heap.size(), 10)
        self.assertGreaterEqual(len(self.heap._items), 10)

    def test_all_items_remove_in_order(self):
        students = [self.make_student("ST005", 50),
                    self.make_student("ST003", 70),
                    self.make_student("ST002", 70),
                    self.make_student("ST001", 90),
                    self.make_student("ST004", 20)]
        for s in students:
            self.heap.push(s)
        actual = [(s.priority, s.student_id)
                  for s in [self.heap.pop() for _ in range(5)]]
        self.assertEqual(actual, [(90, "ST001"), (70, "ST002"),
                                  (70, "ST003"), (50, "ST005"),
                                  (20, "ST004")])

    def test_invalid_capacity(self):
        with self.assertRaises(ValueError):
            MaxHeap(0)

    def test_shared_comparator_contract(self):
        self.assertTrue(has_higher_priority(self.make_student("ST009", 90),
                                            self.make_student("ST001", 80)))
        self.assertTrue(has_higher_priority(self.make_student("ST001", 80),
                                            self.make_student("ST002", 80)))


if __name__ == "__main__":
    unittest.main()