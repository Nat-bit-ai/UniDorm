"""Unit tests for the custom HashTable implementation."""

import unittest

from structures.hash_table import HashTable


class TestHashTable(unittest.TestCase):

    def setUp(self):
        """Create a fresh hash table before each test."""
        self.table = HashTable()

    def test_initial_state(self):
        """A new hash table should be empty."""
        self.assertEqual(self.table.size(), 0)
        self.assertTrue(self.table.is_empty())

    def test_put_and_get(self):
        """Test inserting and retrieving a key-value pair."""
        self.table.put("AAU001", "Saron")

        self.assertEqual(self.table.get("AAU001"), "Saron")
        self.assertEqual(self.table.size(), 1)

    def test_put_multiple_entries(self):
        """Test storing multiple student records."""
        self.table.put("AAU001", "Saron")
        self.table.put("AAU002", "Natnael")
        self.table.put("AAU003", "Yitayish")

        self.assertEqual(self.table.get("AAU001"), "Saron")
        self.assertEqual(self.table.get("AAU002"), "Natnael")
        self.assertEqual(self.table.get("AAU003"), "Yitayish")
        self.assertEqual(self.table.size(), 3)

    def test_update_existing_key(self):
        """Updating a key should not increase the table size."""
        self.table.put("AAU001", "Saron")
        self.table.put("AAU001", "Saron Hailemeskel")

        self.assertEqual(self.table.get("AAU001"), "Saron Hailemeskel")
        self.assertEqual(self.table.size(), 1)

    def test_collision_handling(self):
        """Multiple keys should coexist in the same bucket."""
        table = HashTable(capacity=1)

        table.put("AAU001", "Saron")
        table.put("AAU002", "Natnael")
        table.put("AAU003", "Yitayish")

        self.assertEqual(table.get("AAU001"), "Saron")
        self.assertEqual(table.get("AAU002"), "Natnael")
        self.assertEqual(table.get("AAU003"), "Yitayish")
        self.assertEqual(table.size(), 3)

    def test_contains(self):
        """Test checking whether keys exist."""
        self.table.put("AAU001", "Saron")

        self.assertTrue(self.table.contains("AAU001"))
        self.assertFalse(self.table.contains("AAU999"))

    def test_remove_existing_key(self):
        """Removing a key should return its value and decrease size."""
        self.table.put("AAU001", "Saron")

        removed_value = self.table.remove("AAU001")

        self.assertEqual(removed_value, "Saron")
        self.assertEqual(self.table.size(), 0)
        self.assertFalse(self.table.contains("AAU001"))

    def test_remove_missing_key(self):
        """Removing a nonexistent key should raise KeyError."""
        with self.assertRaises(KeyError):
            self.table.remove("AAU999")

    def test_get_missing_key(self):
        """Retrieving a nonexistent key should raise KeyError."""
        with self.assertRaises(KeyError):
            self.table.get("AAU999")

    def test_delete_and_reinsert(self):
        """A removed key should be insertable again."""
        self.table.put("AAU001", "Saron")
        self.table.remove("AAU001")
        self.table.put("AAU001", "Saron Again")

        self.assertEqual(self.table.get("AAU001"), "Saron Again")
        self.assertEqual(self.table.size(), 1)

    def test_resize(self):
        """The table should double its capacity when load factor exceeds 0.75."""
        table = HashTable(capacity=4)

        table.put("AAU001", "Saron")
        table.put("AAU002", "Natnael")
        table.put("AAU003", "Yitayish")

        self.assertEqual(table.capacity, 4)

        table.put("AAU004", "Selamawit")

        self.assertEqual(table.capacity, 8)
        self.assertEqual(table.size(), 4)

        self.assertEqual(table.get("AAU001"), "Saron")
        self.assertEqual(table.get("AAU002"), "Natnael")
        self.assertEqual(table.get("AAU003"), "Yitayish")
        self.assertEqual(table.get("AAU004"), "Selamawit")

    def test_invalid_capacity(self):
        """Capacity must be greater than zero."""
        with self.assertRaises(ValueError):
            HashTable(capacity=0)

        with self.assertRaises(ValueError):
            HashTable(capacity=-5)


if __name__ == "__main__":
    unittest.main()