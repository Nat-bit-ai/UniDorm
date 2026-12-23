"""Unit tests for linear_search, binary_search and merge_sort."""

import random
import unittest
from typing import Any

from algorithms.search import binary_search, linear_search
from algorithms.sort import merge_sort
from records.models import Room, Student
from structures.dynamic_array import DynamicArray


def make_array(*values: Any) -> DynamicArray:
    """Build a DynamicArray holding values in order (test helper)."""
    array = DynamicArray()
    for value in values:
        array.append(value)
    return array


def to_values(array: DynamicArray) -> list:
    """Copy a DynamicArray into a plain Python list for easy comparison (test helper)."""
    return [array.get(index) for index in range(array.size())]


class TestLinearSearch(unittest.TestCase):
    """Edge cases for linear_search."""

    def test_empty_input(self) -> None:
        self.assertEqual(linear_search(DynamicArray(), 5), -1)

    def test_single_element_found_and_not_found(self) -> None:
        array = make_array(7)
        self.assertEqual(linear_search(array, 7), 0)
        self.assertEqual(linear_search(array, 8), -1)

    def test_found_at_first_middle_and_last(self) -> None:
        array = make_array(9, 4, 6, 1, 3)
        self.assertEqual(linear_search(array, 9), 0)
        self.assertEqual(linear_search(array, 6), 2)
        self.assertEqual(linear_search(array, 3), 4)

    def test_not_found(self) -> None:
        self.assertEqual(linear_search(make_array(1, 2, 3), 99), -1)

    def test_duplicates_return_first_index(self) -> None:
        self.assertEqual(linear_search(make_array(5, 2, 5, 5), 5), 0)
        self.assertEqual(linear_search(make_array(1, 5, 2, 5), 5), 1)

    def test_works_on_unsorted_input(self) -> None:
        self.assertEqual(linear_search(make_array(30, 10, 20), 10), 1)

    def test_key_function_on_students(self) -> None:
        students = make_array(
            Student("S003", "Cara", "Hawassa", 40),
            Student("S001", "Abel", "Adama", 70),
            Student("S002", "Bina", "Jimma", 55),
        )
        self.assertEqual(linear_search(students, "S002", key=lambda s: s.student_id), 2)
        self.assertEqual(linear_search(students, "Abel", key=lambda s: s.name), 1)
        self.assertEqual(linear_search(students, "S999", key=lambda s: s.student_id), -1)

    def test_does_not_change_the_array(self) -> None:
        array = make_array(3, 1, 2)
        linear_search(array, 1)
        self.assertEqual(to_values(array), [3, 1, 2])


class TestBinarySearch(unittest.TestCase):
    """Edge cases for binary_search."""

    def test_empty_input(self) -> None:
        self.assertEqual(binary_search(DynamicArray(), 5), -1)

    def test_single_element_found_and_not_found(self) -> None:
        array = make_array(7)
        self.assertEqual(binary_search(array, 7), 0)
        self.assertEqual(binary_search(array, 3), -1)
        self.assertEqual(binary_search(array, 9), -1)

    def test_every_position_odd_and_even_sizes(self) -> None:
        for size in range(1, 12):
            values = [value * 2 for value in range(size)]
            array = make_array(*values)
            for position, value in enumerate(values):
                self.assertEqual(binary_search(array, value), position)

    def test_boundaries_first_and_last(self) -> None:
        array = make_array(10, 20, 30, 40, 50)
        self.assertEqual(binary_search(array, 10), 0)
        self.assertEqual(binary_search(array, 50), 4)

    def test_not_found_below_between_and_above(self) -> None:
        array = make_array(10, 20, 30, 40)
        self.assertEqual(binary_search(array, 5), -1)
        self.assertEqual(binary_search(array, 25), -1)
        self.assertEqual(binary_search(array, 99), -1)

    def test_duplicates_return_leftmost_index(self) -> None:
        self.assertEqual(binary_search(make_array(1, 2, 2, 2, 3), 2), 1)
        self.assertEqual(binary_search(make_array(4, 4, 4, 4), 4), 0)
        self.assertEqual(binary_search(make_array(1, 1, 2, 3, 3, 3, 3), 3), 3)

    def test_strings(self) -> None:
        array = make_array("A101", "A102", "B201", "C301")
        self.assertEqual(binary_search(array, "B201"), 2)
        self.assertEqual(binary_search(array, "B202"), -1)

    def test_key_function_on_rooms_sorted_by_room_id(self) -> None:
        rooms = make_array(
            Room("R101", "Block A", 4),
            Room("R102", "Block A", 2),
            Room("R201", "Block B", 3),
        )
        self.assertEqual(binary_search(rooms, "R201", key=lambda r: r.room_id), 2)
        self.assertEqual(binary_search(rooms, "R101", key=lambda r: r.room_id), 0)
        self.assertEqual(binary_search(rooms, "R999", key=lambda r: r.room_id), -1)

    def test_agrees_with_linear_search_on_sorted_random_data(self) -> None:
        generator = random.Random(2024)
        values = sorted(generator.randint(0, 40) for _ in range(60))
        array = make_array(*values)
        for target in range(-2, 45):
            binary_index = binary_search(array, target)
            if target in values:
                # leftmost match, which is also what linear search finds first
                self.assertEqual(binary_index, linear_search(array, target))
            else:
                self.assertEqual(binary_index, -1)


class TestMergeSort(unittest.TestCase):
    """Edge cases for merge_sort."""

    def test_empty_input_returns_new_empty_array(self) -> None:
        source = DynamicArray()
        result = merge_sort(source)
        self.assertIsInstance(result, DynamicArray)
        self.assertTrue(result.is_empty())
        self.assertIsNot(result, source)

    def test_single_element(self) -> None:
        result = merge_sort(make_array(42))
        self.assertEqual(to_values(result), [42])

    def test_two_elements(self) -> None:
        self.assertEqual(to_values(merge_sort(make_array(2, 1))), [1, 2])
        self.assertEqual(to_values(merge_sort(make_array(1, 2))), [1, 2])

    def test_unsorted_input(self) -> None:
        result = merge_sort(make_array(5, 3, 8, 1, 9, 2, 7))
        self.assertEqual(to_values(result), [1, 2, 3, 5, 7, 8, 9])

    def test_already_sorted_input(self) -> None:
        result = merge_sort(make_array(1, 2, 3, 4, 5))
        self.assertEqual(to_values(result), [1, 2, 3, 4, 5])

    def test_reverse_sorted_input(self) -> None:
        result = merge_sort(make_array(5, 4, 3, 2, 1))
        self.assertEqual(to_values(result), [1, 2, 3, 4, 5])

    def test_duplicates(self) -> None:
        result = merge_sort(make_array(3, 1, 3, 2, 1, 3))
        self.assertEqual(to_values(result), [1, 1, 2, 3, 3, 3])

    def test_all_equal(self) -> None:
        result = merge_sort(make_array(4, 4, 4, 4))
        self.assertEqual(to_values(result), [4, 4, 4, 4])

    def test_negative_numbers_and_strings(self) -> None:
        self.assertEqual(to_values(merge_sort(make_array(0, -5, 3, -1))), [-5, -1, 0, 3])
        self.assertEqual(
            to_values(merge_sort(make_array("pear", "apple", "fig"))),
            ["apple", "fig", "pear"],
        )

    def test_reverse_flag(self) -> None:
        result = merge_sort(make_array(2, 9, 4, 4, 1), reverse=True)
        self.assertEqual(to_values(result), [9, 4, 4, 2, 1])

    def test_key_function(self) -> None:
        result = merge_sort(make_array("ccc", "a", "bb"), key=len)
        self.assertEqual(to_values(result), ["a", "bb", "ccc"])

    def test_original_array_is_not_changed(self) -> None:
        source = make_array(3, 1, 2)
        result = merge_sort(source)
        self.assertEqual(to_values(source), [3, 1, 2])
        self.assertEqual(to_values(result), [1, 2, 3])
        self.assertIsNot(result, source)

    def test_sort_is_stable_for_equal_keys(self) -> None:
        pairs = make_array(("b", 1), ("a", 1), ("c", 0), ("d", 1), ("e", 0))
        result = merge_sort(pairs, key=lambda pair: pair[1])
        self.assertEqual(
            to_values(result),
            [("c", 0), ("e", 0), ("b", 1), ("a", 1), ("d", 1)],
        )

    def test_stable_when_reversed(self) -> None:
        pairs = make_array(("b", 1), ("a", 1), ("c", 0), ("d", 1))
        result = merge_sort(pairs, key=lambda pair: pair[1], reverse=True)
        self.assertEqual(
            to_values(result),
            [("b", 1), ("a", 1), ("d", 1), ("c", 0)],
        )

    def test_matches_python_sorted_on_random_data(self) -> None:
        generator = random.Random(7)
        for size in (0, 1, 2, 3, 10, 33, 100):
            values = [generator.randint(-50, 50) for _ in range(size)]
            result = merge_sort(make_array(*values))
            self.assertEqual(to_values(result), sorted(values))
            result_reversed = merge_sort(make_array(*values), reverse=True)
            self.assertEqual(to_values(result_reversed), sorted(values, reverse=True))

    def test_rooms_ordered_by_dormitory_then_room_id(self) -> None:
        # This is how allocate() will order rooms before assigning beds.
        rooms = make_array(
            Room("R201", "Block B", 3),
            Room("R102", "Block A", 2),
            Room("R301", "Block A", 4),
            Room("R101", "Block A", 4),
            Room("R001", "Block C", 1),
        )
        result = merge_sort(rooms, key=lambda r: (r.dormitory, r.room_id))
        self.assertEqual(
            [room.room_id for room in to_values(result)],
            ["R101", "R102", "R301", "R201", "R001"],
        )


class TestMergeSortStudents(unittest.TestCase):
    """merge_sort must follow has_higher_priority whenever it sorts Students."""

    def setUp(self) -> None:
        self.students = make_array(
            Student("S005", "Eden", "Adama", 40),
            Student("S002", "Bina", "Jimma", 90),
            Student("S004", "Dawit", "Gondar", 40),
            Student("S001", "Abel", "Mekelle", 90),
            Student("S003", "Cara", "Hawassa", 65),
        )

    def ids(self, array: DynamicArray) -> list:
        return [student.student_id for student in to_values(array)]

    def test_higher_priority_first_with_ties_by_student_id(self) -> None:
        result = merge_sort(self.students)
        self.assertEqual(self.ids(result), ["S001", "S002", "S003", "S004", "S005"])

    def test_key_and_reverse_are_ignored_for_students(self) -> None:
        expected = ["S001", "S002", "S003", "S004", "S005"]
        by_name = merge_sort(self.students, key=lambda s: s.name)
        backwards = merge_sort(self.students, reverse=True)
        both = merge_sort(self.students, key=lambda s: s.location, reverse=True)
        self.assertEqual(self.ids(by_name), expected)
        self.assertEqual(self.ids(backwards), expected)
        self.assertEqual(self.ids(both), expected)

    def test_priority_ties_are_deterministic_in_any_input_order(self) -> None:
        first = merge_sort(self.students)
        shuffled = make_array(
            self.students.get(3),
            self.students.get(4),
            self.students.get(0),
            self.students.get(2),
            self.students.get(1),
        )
        second = merge_sort(shuffled)
        self.assertEqual(self.ids(first), self.ids(second))

    def test_boundary_priorities_zero_and_hundred(self) -> None:
        students = make_array(
            Student("S010", "Low", "Addis Ababa", 0),
            Student("S011", "High", "Tigray", 100),
            Student("S012", "Mid", "Bahir Dar", 50),
        )
        self.assertEqual(self.ids(merge_sort(students)), ["S011", "S012", "S010"])

    def test_student_ids_compared_as_text(self) -> None:
        students = make_array(
            Student("S10", "Ten", "Adama", 50),
            Student("S9", "Nine", "Adama", 50),
        )
        # As text "S10" < "S9", so S10 is served first.
        self.assertEqual(self.ids(merge_sort(students)), ["S10", "S9"])

    def test_single_student_and_original_unchanged(self) -> None:
        one = make_array(Student("S001", "Abel", "Adama", 10))
        self.assertEqual(self.ids(merge_sort(one)), ["S001"])
        before = self.ids(self.students)
        merge_sort(self.students)
        self.assertEqual(self.ids(self.students), before)

    def test_sorted_students_match_python_reference_on_random_data(self) -> None:
        generator = random.Random(11)
        students = DynamicArray()
        reference = []
        for number in range(80):
            student = Student("S%03d" % number, "N%d" % number, "X", generator.randint(0, 100))
            students.append(student)
            reference.append(student)
        reference.sort(key=lambda s: (-s.priority, s.student_id))
        result = merge_sort(students)
        self.assertEqual(to_values(result), reference)


if __name__ == "__main__":
    unittest.main()
