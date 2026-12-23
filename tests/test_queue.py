import unittest
from structures.circular_queue import CircularQueue


class TestCircularQueue(unittest.TestCase):
    def test_dequeue_empty(self):
      queue = CircularQueue(3)

      with self.assertRaises(IndexError):
          queue.dequeue()

    def test_fifo(self):
      queue = CircularQueue(3)

      queue.enqueue("Hana")
      queue.enqueue("Sara")
      queue.enqueue("Eden")

      self.assertEqual(queue.dequeue(), "Hana")
      self.assertEqual(queue.dequeue(), "Sara")
      self.assertEqual(queue.dequeue(), "Eden")

    def test_wraparound(self):
      queue = CircularQueue(3)

      queue.enqueue("Hana")
      queue.enqueue("Sara")
      queue.enqueue("Eden")

      queue.dequeue()

      queue.enqueue("Meron")

      self.assertEqual(queue.dequeue(), "Sara")
      self.assertEqual(queue.dequeue(), "Eden")
      self.assertEqual(queue.dequeue(), "Meron")
    def test_enqueue_full(self):
      queue = CircularQueue(2)

      queue.enqueue("Hana")
      queue.enqueue("Sara")

      with self.assertRaises(OverflowError):
          queue.enqueue("Eden")
    def test_size(self):
      queue = CircularQueue(3)

      self.assertEqual(queue.size(), 0)

      queue.enqueue("Hana")
      queue.enqueue("Sara")

      self.assertEqual(queue.size(), 2)

      queue.dequeue()

      self.assertEqual(queue.size(), 1)

if __name__ == "__main__":
    unittest.main()