"""Custom hash table implementation using separate chaining."""

from typing import Any


class HashTable:
    """Hash table mapping keys to values using chaining for collision resolution."""

    def __init__(self, capacity: int = 16) -> None:
        """Initialize an empty hash table with the given initial bucket capacity."""
        if capacity <= 0:
            raise ValueError("Capacity must be greater than zero.")

        self.capacity = capacity
        self.buckets = [[] for _ in range(capacity)]
        self._size = 0
        self.load_factor = 0.75

    def _hash(self, key: Any) -> int:
        """Calculate a bucket index using a custom hash function."""
        hash_value = 0

        for char in str(key):
            hash_value = (hash_value * 31 + ord(char)) % self.capacity

        return hash_value

    def put(self, key: Any, value: Any) -> None:
        """Insert or update the value associated with the given key."""
        index = self._hash(key)
        bucket = self.buckets[index]

        # Update the value if the key already exists.
        for i, (existing_key, _) in enumerate(bucket):
            if existing_key == key:
                bucket[i] = (key, value)
                return

        # Otherwise, add a new key-value pair.
        bucket.append((key, value))
        self._size += 1

        # Resize when the load factor becomes too high.
        if self._size / self.capacity > self.load_factor:
            self._resize()

    def get(self, key: Any) -> Any:
        """Return the value associated with the given key."""
        index = self._hash(key)

        for existing_key, value in self.buckets[index]:
            if existing_key == key:
                return value

        raise KeyError(f"Key not found: {key}")

    def remove(self, key: Any) -> Any:
        """Remove the entry for the given key."""
        index = self._hash(key)
        bucket = self.buckets[index]

        for i, (existing_key, value) in enumerate(bucket):
            if existing_key == key:
                bucket.pop(i)
                self._size -= 1
                return value

        raise KeyError(f"Key not found: {key}")

    def contains(self, key: Any) -> bool:
        """Return True if the key exists in the hash table."""
        index = self._hash(key)

        for existing_key, _ in self.buckets[index]:
            if existing_key == key:
                return True

        return False

    def size(self) -> int:
        """Return the number of key-value pairs stored in the hash table."""
        return self._size

    def is_empty(self) -> bool:
        """Return True if the hash table contains no entries."""
        return self._size == 0

    def _resize(self) -> None:
        """Double the capacity and reinsert all existing entries."""
        old_buckets = self.buckets

        self.capacity *= 2
        self.buckets = [[] for _ in range(self.capacity)]

        for bucket in old_buckets:
            for key, value in bucket:
                index = self._hash(key)
                self.buckets[index].append((key, value))