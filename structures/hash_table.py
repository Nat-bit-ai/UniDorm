"""Custom hash table implementation using separate chaining."""

from typing import Any


class HashTable:
    """Hash table mapping keys to values using chaining for collision resolution."""

    def __init__(self, capacity: int = 16) -> None:
        """Initialize an empty hash table with the given initial bucket capacity."""
        pass

    def put(self, key: Any, value: Any) -> None:
        """Insert or update the value associated with the given key."""
        pass

    def get(self, key: Any) -> Any:
        """Return the value associated with the given key."""
        pass

    def remove(self, key: Any) -> Any:
        """Remove the entry for the given key."""
        pass

    def contains(self, key: Any) -> bool:
        """Return True if the key exists in the hash table."""
        pass

    def size(self) -> int:
        """Return the number of key-value pairs stored in the hash table."""
        pass

    def is_empty(self) -> bool:
        """Return True if the hash table contains no entries."""
        pass
