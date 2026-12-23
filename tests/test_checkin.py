"""Tests for CheckInManager."""

import unittest
from unittest.mock import patch

from records.checkin import CheckInManager

USE_FAKES = False  # set to False once the real structures are merged into dev


# ---------- throwaway fakes (tests only, built-ins are fine here) ----------
class FakeHashTable:
    def __init__(self):
        self._data = {}

    def put(self, key, value):
        self._data[key] = value

    def get(self, key):
        return self._data.get(key)

    def contains(self, key):
        return key in self._data

    def size(self):
        return len(self._data)


class FakeCircularQueue:
    def __init__(self, capacity=10):
        self._items = []

    def enqueue(self, item):
        self._items.append(item)

    def dequeue(self):
        return self._items.pop(0)

    def is_empty(self):
        return not self._items


class FakeLinkedList:
    def __init__(self):
        self._items = []

    def add(self, item):
        self._items.append(item)

    def find(self, item):
        for current in self._items:
            if current == item:
                return current
        return None

    def remove(self, item):
        self._items.remove(item)


class FakeRoom:
    def __init__(self, room_id, capacity, occupied):
        self.room_id = room_id
        self.capacity = capacity
        self.occupied = occupied


class FakeRooms:
    def __init__(self, rooms):
        self._rooms = rooms

    def size(self):
        return len(self._rooms)

    def get(self, index):
        return self._rooms[index]


class FakeResult:
    def __init__(self, placements):
        self.assignments = FakeHashTable()
        for student_id, room_id in placements.items():
            self.assignments.put(student_id, room_id)


# ------------------------------- tests -------------------------------------
class TestCheckInManager(unittest.TestCase):
    def setUp(self):
        if USE_FAKES:
            for name, fake in (
                ("HashTable", FakeHashTable),
                ("CircularQueue", FakeCircularQueue),
                ("LinkedList", FakeLinkedList),
            ):
                patcher = patch(f"records.checkin.{name}", fake)
                patcher.start()
                self.addCleanup(patcher.stop)

        self.rooms = FakeRooms([FakeRoom("A-101", 1, 1), FakeRoom("A-102", 1, 1)])
        result = FakeResult({"S1": "A-101", "S3": "A-102"})  # S2 has no room
        self.manager = CheckInManager(result, self.rooms)

    def test_verify_placement(self):
        self.assertEqual(self.manager.verify_placement("S1"), "A-101")
        self.assertIsNone(self.manager.verify_placement("S2"))

    def test_checkin_without_placement_fails(self):
        with self.assertRaises(ValueError):
            self.manager.request_checkin("S2")

    def test_double_checkin_request_fails(self):
        self.manager.request_checkin("S1")
        with self.assertRaises(ValueError):
            self.manager.request_checkin("S1")

    def test_fifo_order(self):
        self.manager.request_checkin("S3")
        self.manager.request_checkin("S1")
        self.assertEqual(self.manager.process_next(), "S3")
        self.assertEqual(self.manager.process_next(), "S1")

    def test_process_next_on_empty_queue(self):
        self.assertIsNone(self.manager.process_next())

    def test_issue_before_checkin_fails(self):
        with self.assertRaises(ValueError):
            self.manager.issue_item("S1", "key", 1)

    def test_issue_while_only_queued_fails(self):
        self.manager.request_checkin("S1")
        with self.assertRaises(ValueError):
            self.manager.issue_item("S1", "key", 1)

    def test_issue_and_return_item(self):
        self.manager.request_checkin("S1")
        self.manager.process_next()
        self.manager.issue_item("S1", "key", 1)
        self.manager.return_item("S1", "key")  # should not raise

    def test_double_return_fails(self):
        self.manager.request_checkin("S1")
        self.manager.process_next()
        self.manager.issue_item("S1", "key", 1)
        self.manager.return_item("S1", "key")
        with self.assertRaises(ValueError):
            self.manager.return_item("S1", "key")

    def test_invalid_quantity_fails(self):
        self.manager.request_checkin("S1")
        self.manager.process_next()
        with self.assertRaises(ValueError):
            self.manager.issue_item("S1", "key", 0)

    def test_occupancy_known_and_unknown_room(self):
        self.assertEqual(self.manager.occupancy("A-101"), 1)
        with self.assertRaises(ValueError):
            self.manager.occupancy("Z-999")

    def test_occupancy_never_above_capacity(self):
        for index in range(self.rooms.size()):
            room = self.rooms.get(index)
            self.assertLessEqual(self.manager.occupancy(room.room_id), room.capacity)

    def test_missing_arguments_fail(self):
        with self.assertRaises(ValueError):
            CheckInManager(None, self.rooms)

    def test_queue_status_cancel_and_checkout(self):
        self.manager.request_checkin("S1")
        self.manager.request_checkin("S3")
        self.assertEqual(self.manager.get_student_status("S1"), "queued")
        self.assertIsNone(self.manager.get_student_status("S2"))

        queued = self.manager.get_queued_students()
        self.assertEqual([queued.get(i) for i in range(queued.size())], ["S1", "S3"])

        self.manager.cancel_checkin("S1")
        self.assertIsNone(self.manager.get_student_status("S1"))
        with self.assertRaises(ValueError):
            self.manager.cancel_checkin("S1")

        self.assertEqual(self.manager.process_next(), "S3")
        self.assertEqual(self.manager.get_student_status("S3"), "checked_in")
        checked = self.manager.get_checked_in_students()
        self.assertEqual([checked.get(i) for i in range(checked.size())], ["S3"])

        with self.assertRaises(ValueError):
            self.manager.cancel_checkin("S3")

        self.manager.checkout_student("S3")
        self.assertIsNone(self.manager.get_student_status("S3"))
        self.assertTrue(self.manager.get_checked_in_students().is_empty())
        with self.assertRaises(ValueError):
            self.manager.checkout_student("S3")

    def test_list_and_update_issued_items_and_checkout_guard(self):
        self.manager.request_checkin("S1")
        self.manager.request_checkin("S3")
        self.manager.process_next()
        self.manager.process_next()

        self.manager.issue_item("S1", "Key", 1)
        self.manager.issue_item("S1", "Key", 2)  # increments to 3
        self.manager.issue_item("S3", "Pillow", 1)

        s1_items = self.manager.list_issued_items("S1")
        self.assertEqual(s1_items.size(), 1)
        self.assertEqual(s1_items.get(0).quantity, 3)

        all_items = self.manager.list_issued_items()
        self.assertEqual(all_items.size(), 2)

        updated = self.manager.update_issued_item_quantity("S1", "Key", 5)
        self.assertEqual(updated.quantity, 5)
        with self.assertRaises(ValueError):
            self.manager.update_issued_item_quantity("S1", "Key", 0)
        with self.assertRaises(ValueError):
            self.manager.update_issued_item_quantity("S1", "Missing", 1)

        with self.assertRaises(ValueError):
            self.manager.checkout_student("S1")

        self.manager.return_item("S1", "Key")
        self.manager.checkout_student("S1")
        self.assertIsNone(self.manager.get_student_status("S1"))


if __name__ == "__main__":
    unittest.main()