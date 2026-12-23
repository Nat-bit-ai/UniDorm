<p align="center">
  <img src="assets/logo.jpeg" alt="UniDorm logo" width="260">
</p>

<h1 align="center">UniDorm</h1>

<p align="center">
  Dormitory allocation and student check-in system built from scratch in Python.<br>
  <em>Data Structures and Algorithms (CoSc-M2112) · Section 2 · Group 2 · Phase 2</em>
</p>

---

## About

UniDorm takes a list of students and a list of dormitory rooms, then:

1. **Allocates** rooms to students by priority (higher priority first, ties broken by smaller student ID).
2. Puts students who don't fit on an ordered **waiting list**.
3. Manages **check-in** in first-come, first-served order, and tracks **issued items** (keys, pillows, etc.).

Every data structure and algorithm is implemented by hand, with no built-in `sort`, `dict`, or `collections` shortcuts.

## Data Structures and Algorithms

| Component | File | Used for |
|---|---|---|
| Dynamic Array | `structures/dynamic_array.py` | Student, room, and waiting lists |
| Hash Table | `structures/hash_table.py` | Student → room assignments, check-in status |
| Circular Queue | `structures/circular_queue.py` | FIFO check-in line |
| Max-Heap (priority queue) | `structures/max_heap.py` | Serving students by priority |
| Linked List | `structures/linked_list.py` | Issued items |
| Merge Sort | `algorithms/sort.py` | Ordering rooms and ranking students |
| Linear / Binary Search | `algorithms/search.py` | Finding rooms |
| Allocation | `algorithms/allocation.py` | Placing students into rooms |
| Check-in Manager | `records/checkin.py` | Queue, placement checks, issued items |

## How It Works

```
CSV files → load → Max-Heap (by priority) → fill rooms in order → placed students / waiting list
                                                                        ↓
                                                  Circular Queue → check in → issue / return items
```

## Project Structure

```
UniDorm/
├── algorithms/    # allocation, search, sort
├── structures/    # dynamic array, hash table, circular queue, heap, linked list
├── records/       # models, CSV loader, check-in manager
├── data/          # sample_students.csv, sample_rooms.csv
├── tests/         # unit tests for every component
├── assets/        # logo
├── main.py        # live demo
└── REPORT.md      # progress report
```

## Run and Test

Requires Python 3 (no external packages needed).

```bash
python main.py                                # run the demo
python -m unittest discover -s tests -t .     # run all tests
python -m unittest tests.test_heap            # run one test file
```

## Team

See [REPORT.md](REPORT.md) for the full list of members and the component each one built.