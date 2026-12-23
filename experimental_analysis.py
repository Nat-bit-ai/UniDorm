"""UniDorm Phase 3: Experimental Performance Analysis.

Measures execution time for the project's actual custom data structures
and algorithms at increasing input sizes.

Run from the project root:
    python experimental_analysis.py

Outputs:
    results/phase3_timings.csv
    results/algorithm_timings.png
    results/data_structure_timings.png
"""

import csv
import statistics
import time
from pathlib import Path

from algorithms.allocation import allocate
from algorithms.search import binary_search, linear_search
from algorithms.sort import merge_sort

from structures.circular_queue import CircularQueue
from structures.dynamic_array import DynamicArray
from structures.hash_table import HashTable
from structures.linked_list import LinkedList
from structures.max_heap import MaxHeap

from records.models import Student, Room


# ---------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------

INPUT_SIZES = (100, 500, 1000, 2000, 5000)
REPEATS = 5

ROOT = Path(__file__).resolve().parent
RESULTS_DIR = ROOT / "results"


# ---------------------------------------------------------
# DATA GENERATION
# ---------------------------------------------------------

def make_numbers(n, descending=False):
    """Create test numbers using the custom DynamicArray."""
    items = DynamicArray()

    for i in range(n):
        if descending:
            items.append(n - i)
        else:
            items.append(i)

    return items


def make_students(n):
    """Generate n student records."""
    students = DynamicArray()

    for i in range(n):
        student = Student(
            f"S{i:06d}",
            f"Student {i}",
            "Addis Ababa",
            i % 101
        )
        students.append(student)

    return students


def make_rooms(n):
    """Generate enough rooms to accommodate all students."""
    rooms = DynamicArray()

    room_count = (n + 9) // 10

    for i in range(room_count):
        room = Room(
            f"R{i:06d}",
            "Dormitory A",
            10
        )
        rooms.append(room)

    return rooms


# ---------------------------------------------------------
# TIMING HELPER
# ---------------------------------------------------------

def measure(operation):
    """Return the median execution time in milliseconds."""
    measurements = []

    for _ in range(REPEATS):
        start = time.perf_counter()
        operation()
        end = time.perf_counter()

        measurements.append((end - start) * 1000)

    return statistics.median(measurements)


# ---------------------------------------------------------
# DYNAMIC ARRAY
# ---------------------------------------------------------

def benchmark_dynamic_array(n):
    """Measure appending n elements."""
    def operation():
        items = DynamicArray()

        for i in range(n):
            items.append(i)

    return measure(operation)


# ---------------------------------------------------------
# LINKED LIST
# ---------------------------------------------------------

def benchmark_linked_list_add(n):
    """Measure inserting n elements into a linked list."""
    def operation():
        linked = LinkedList()

        for i in range(n):
            linked.add(i)

    return measure(operation)


def benchmark_linked_list_find(n):
    """Measure repeated searches for the last element."""
    linked = LinkedList()

    for i in range(n):
        linked.add(i)

    repetitions = 10

    def operation():
        for _ in range(repetitions):
            linked.find(n - 1)

    return measure(operation)


# ---------------------------------------------------------
# CIRCULAR QUEUE
# ---------------------------------------------------------

def benchmark_queue_enqueue(n):
    """Measure enqueueing n elements."""
    def operation():
        queue = CircularQueue(n)

        for i in range(n):
            queue.enqueue(i)

    return measure(operation)


def benchmark_queue_dequeue(n):
    """Measure dequeueing n elements."""
    queue = CircularQueue(n)

    for i in range(n):
        queue.enqueue(i)

    def operation():
        current_queue = CircularQueue(n)

        for i in range(n):
            current_queue.enqueue(i)

        for _ in range(n):
            current_queue.dequeue()

    return measure(operation)


# ---------------------------------------------------------
# MAX HEAP
# ---------------------------------------------------------

def benchmark_heap_push(n):
    """Measure inserting n students into a max heap."""
    students = make_students(n)

    def operation():
        heap = MaxHeap(n)

        for i in range(n):
            heap.push(students.get(i))

    return measure(operation)


def benchmark_heap_pop(n):
    """Measure removing all n elements from a max heap."""
    students = make_students(n)

    def operation():
        heap = MaxHeap(n)

        for i in range(n):
            heap.push(students.get(i))

        for _ in range(n):
            heap.pop()

    return measure(operation)


# ---------------------------------------------------------
# HASH TABLE
# ---------------------------------------------------------

def benchmark_hash_insert(n):
    """Measure inserting n student records into a hash table."""
    def operation():
        table = HashTable()

        for i in range(n):
            table.put(f"S{i:06d}", i)

    return measure(operation)


def benchmark_hash_lookup(n):
    """Measure retrieving n existing records."""
    table = HashTable()

    for i in range(n):
        table.put(f"S{i:06d}", i)

    def operation():
        for i in range(n):
            table.get(f"S{i:06d}")

    return measure(operation)


# ---------------------------------------------------------
# MERGE SORT
# ---------------------------------------------------------

def benchmark_merge_sort(n):
    """Measure sorting n elements."""
    items = make_numbers(n, descending=True)

    def operation():
        merge_sort(items)

    return measure(operation)


# ---------------------------------------------------------
# SEARCH ALGORITHMS
# ---------------------------------------------------------

def benchmark_linear_search(n):
    """Measure searching for the last element in an array."""
    items = make_numbers(n)

    def operation():
        linear_search(items, n - 1)

    return measure(operation)


def benchmark_binary_search(n):
    """Measure binary search on an already sorted array."""
    items = make_numbers(n)

    def operation():
        binary_search(items, n - 1)

    return measure(operation)


def benchmark_sort_and_binary_search(n):
    """Measure the complete process: sorting followed by binary search."""
    items = make_numbers(n, descending=True)

    def operation():
        sorted_items = merge_sort(items)
        binary_search(sorted_items, n)

    return measure(operation)


# ---------------------------------------------------------
# ROOM ALLOCATION
# ---------------------------------------------------------

def benchmark_allocation(n):
    """Measure the complete student-to-room allocation algorithm."""
    students = make_students(n)

    def operation():
        rooms = make_rooms(n)
        allocate(students, rooms)

    return measure(operation)


# ---------------------------------------------------------
# RUN ALL EXPERIMENTS
# ---------------------------------------------------------

def run_experiments():
    """Run every experiment for every input size."""

    experiments = [
        ("Dynamic Array Append", benchmark_dynamic_array),
        ("Linked List Add", benchmark_linked_list_add),
        ("Linked List Find", benchmark_linked_list_find),
        ("Circular Queue Enqueue", benchmark_queue_enqueue),
        ("Circular Queue Dequeue", benchmark_queue_dequeue),
        ("Max Heap Push", benchmark_heap_push),
        ("Max Heap Pop", benchmark_heap_pop),
        ("Hash Table Insert", benchmark_hash_insert),
        ("Hash Table Lookup", benchmark_hash_lookup),
        ("Merge Sort", benchmark_merge_sort),
        ("Linear Search", benchmark_linear_search),
        ("Binary Search", benchmark_binary_search),
        ("Sort + Binary Search", benchmark_sort_and_binary_search),
        ("Room Allocation", benchmark_allocation),
    ]

    results = []

    total = len(experiments) * len(INPUT_SIZES)
    completed = 0

    print("\nUNIDORM EXPERIMENTAL PERFORMANCE ANALYSIS")
    print("=" * 55)

    for n in INPUT_SIZES:
        print(f"\nInput size: {n}")

        for name, function in experiments:
            elapsed = function(n)

            results.append({
                "input_size": n,
                "operation": name,
                "time_ms": elapsed
            })

            completed += 1

            print(
                f"{name:<28} "
                f"{elapsed:>12.6f} ms"
            )

    print("\nCompleted:", completed, "experiments.")

    return results


# ---------------------------------------------------------
# SAVE RESULTS TO CSV
# ---------------------------------------------------------

def save_csv(results):
    """Save all measurements to a CSV file."""

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    output_path = RESULTS_DIR / "phase3_timings.csv"

    with open(output_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["input_size", "operation", "time_ms"]
        )

        writer.writeheader()
        writer.writerows(results)

    print("\nCSV results saved to:")
    print(output_path)


# ---------------------------------------------------------
# GENERATE GRAPHS
# ---------------------------------------------------------

def generate_graphs(results):
    """Generate performance graphs if matplotlib is installed."""

    try:
        import matplotlib.pyplot as plt

    except ImportError:
        print(
            "\nMatplotlib is not installed. "
            "The CSV file was saved successfully, "
            "but graphs were not generated."
        )
        print("Install it using: python -m pip install matplotlib")
        return

    # Graph 1: Algorithms
    algorithm_names = [
        "Merge Sort",
        "Linear Search",
        "Binary Search",
        "Sort + Binary Search",
        "Room Allocation"
    ]

    plt.figure(figsize=(10, 6))

    for name in algorithm_names:
        sizes = []
        times = []

        for row in results:
            if row["operation"] == name:
                sizes.append(row["input_size"])
                times.append(row["time_ms"])

        plt.plot(sizes, times, marker="o", label=name)

    plt.xlabel("Input Size (n)")
    plt.ylabel("Execution Time (milliseconds)")
    plt.title("UniDorm Algorithm Performance")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()

    graph_path = RESULTS_DIR / "algorithm_timings.png"
    plt.savefig(graph_path)
    plt.close()

    print("\nAlgorithm graph saved to:")
    print(graph_path)

    # Graph 2: Data structures
    structure_names = [
        "Dynamic Array Append",
        "Linked List Add",
        "Linked List Find",
        "Circular Queue Enqueue",
        "Circular Queue Dequeue",
        "Max Heap Push",
        "Max Heap Pop",
        "Hash Table Insert",
        "Hash Table Lookup"
    ]

    plt.figure(figsize=(12, 7))

    for name in structure_names:
        sizes = []
        times = []

        for row in results:
            if row["operation"] == name:
                sizes.append(row["input_size"])
                times.append(row["time_ms"])

        plt.plot(sizes, times, marker="o", label=name)

    plt.xlabel("Input Size (n)")
    plt.ylabel("Execution Time (milliseconds)")
    plt.title("UniDorm Data Structure Performance")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()

    graph_path = RESULTS_DIR / "data_structure_timings.png"
    plt.savefig(graph_path)
    plt.close()

    print("\nData structure graph saved to:")
    print(graph_path)


# ---------------------------------------------------------
# MAIN
# ---------------------------------------------------------

def main():
    results = run_experiments()

    save_csv(results)

    generate_graphs(results)

    print("\n" + "=" * 55)
    print("EXPERIMENTAL ANALYSIS COMPLETED.")
    print("Check the results folder for your CSV file and graphs.")
    print("=" * 55)


if __name__ == "__main__":
    main()