# UniDorm Phase 2 – Progress Report

**Course:** Data Structures and Algorithms (CoSc-M2112), Section 2, Group 2

---

## 1. Implemented Features (Per Component)

| # | Member | Component | Implemented Files & Features |
|---|--------|-----------|------------------------------|
| 1 | Yitayish Getachew (`UGR/2249/17`) | Dynamic Array & Record Models | [`DynamicArray`](structures/dynamic_array.py) backed by a fixed-size `[None] * capacity` block with automatic 2x resizing (`append`, `get`, `insert`, `remove`, `size`, `is_empty`); [`Student`](records/models.py), [`Room`](records/models.py), [`Dormitory`](records/models.py), and [`has_higher_priority`](records/models.py) (higher priority first, tie-break by smaller `student_id`). |
| 2 | Saron H/Meskel (`UGR/8071/17`) | Hash Table | [`HashTable`](structures/hash_table.py) with custom polynomial rolling hash, separate chaining, load-factor (`0.75`) 2x resizing, and `put`, `get`, `remove`, `contains`, `size`, `is_empty`. |
| 3 | Natnael Zerihun Tadesse (`UGR/6560/17`) | Allocation, Repo Lead & Demo | [`AllocationResult`](algorithms/allocation.py) and [`allocate`](algorithms/allocation.py) (orders rooms by `(dormitory, room_id)` via `merge_sort`, serves students via `MaxHeap`, assigns beds without exceeding capacity, and places overflow on `waiting_list` in priority order); live integration demo in [`main.py`](main.py); repo setup, branch protection, and integration checks. |
| 4 | Selamawit G/Wold (`UGR/3717/17`) | Circular Queue, Sample Data & CSV Loader | [`CircularQueue`](structures/circular_queue.py) backed by a fixed-capacity circular array (`enqueue`, `dequeue`, `peek`, `size`, `is_empty`, `is_full`); [`load_students`](records/loader.py) and [`load_rooms`](records/loader.py) with `FileNotFoundError` and column-count `ValueError` validation; [`sample_students.csv`](data/sample_students.csv) (23 students) and [`sample_rooms.csv`](data/sample_rooms.csv) (3 rooms, 21 beds). |
| 5 | Yusra Abdurahman (`UGR/2672/17`) | Priority Queue (Max-Heap) | [`MaxHeap`](structures/max_heap.py) backed by a resizable `[None] * capacity` block and ordered strictly by `has_higher_priority` (`push`, `pop`, `peek`, `size`, `is_empty`). |
| 6 | Melat Gebeyehu (`UGR/3336/17`) | Singly Linked List | [`LinkedList`](structures/linked_list.py) using internal `_Node` objects with `next_node` references (`add`, `remove`, `find`, `size`, `is_empty`) supporting equality-based lookup and removal. |
| 7 | Tewodros Adane (`UGR/8594/17`) | Searching & Sorting | [`linear_search`](algorithms/search.py), [`binary_search`](algorithms/search.py) (leftmost match on sorted input), and [`merge_sort`](algorithms/sort.py) (stable, supports `key`/`reverse`, and enforces `has_higher_priority` for `Student` items). |
| 8 | Yakob Abdisa (`UGR/5620/17`) | Record Management & Report | [`CheckInManager`](records/checkin.py) and `IssuedItem` wiring `AllocationResult`, `CircularQueue`, `HashTable`, and `LinkedList` (`request_checkin`, `process_next`, `verify_placement`, `issue_item`, `return_item`, `occupancy`); progress report in `REPORT.md`. |

---

## 2. Test Results

Full suite executed on `dev` after integrating all components (`USE_FAKES = False` in `tests/test_checkin.py`):

```bash
python -m unittest discover -s tests -t .
```

**Result:** **118 / 118 tests passed** (`Ran 118 tests in 0.015s — OK`).

| Test File | Tests | Status | Key Edge Cases Verified |
|-----------|------:|--------|-------------------------|
| `tests/test_dynamic_array.py` | 4 | Pass | Empty array, out-of-range indices, resize at capacity, middle insert/remove |
| `tests/test_models.py` | 4 | Pass | Student/Room/Dormitory initialization, default `occupied=0`, priority ties |
| `tests/test_hash_table.py` | 12 | Pass | Missing key `KeyError`, collisions, duplicate key update, delete & reinsert, resize |
| `tests/test_queue.py` | 5 | Pass | Empty dequeue, full queue `OverflowError`, wraparound, FIFO order, `size()` |
| `tests/test_loader.py` | 6 | Pass | Valid CSV loading, missing file `FileNotFoundError`, invalid column counts |
| `tests/test_heap.py` | 13 | Pass | Empty `pop`/`peek`, single item, equal-priority tie-break, resize, `None` guard |
| `tests/test_linked_list.py` | 9 | Pass | Empty list, head/middle/tail removal, missing node, double remove, equality match |
| `tests/test_search_sort.py` | 40 | Pass | Empty/single input, duplicates, already/reverse sorted, stability, student priority rules |
| `tests/test_allocation.py` | 12 | Pass | Zero capacity, more students than beds, priority ties, room ordering, CSV integration |
| `tests/test_checkin.py` | 13 | Pass | Unplaced check-in, double check-in, FIFO processing, double return, occupancy <= capacity |

**End-to-end demo (`python main.py`):** Exited with code `0`. Loaded 23 students and 3 rooms (21 beds), placed 21 students (`R001: 6/6`, `R002: 7/7`, `R003: 8/8`), waitlisted 2 lowest-priority students (`UGR/9876/17`, `UGR/4444/17`) in priority order, verified `linear_search`/`binary_search`, and demonstrated `CheckInManager` queue, placement verification, occupancy lookup, item issue/return, and double-return rejection.

---

## 3. Challenges

1. **Interface & stub alignment across 8 contributors:** Some initial feature branches diverged from the agreed `dev` stubs (e.g., extra duplicate files, `pytest` instead of built-in `unittest`, `Node.next` instead of `next_node`, and custom `IssuedItem` methods inside `LinkedList`). Reviewing each branch against the `dev` stubs before merging resolved all mismatches without runtime integration errors.
2. **Testing dependent modules before dependencies merged:** `CheckInManager` depended on `HashTable`, `CircularQueue`, `LinkedList`, and `AllocationResult`. Using a `USE_FAKES` toggle in `tests/test_checkin.py` allowed parallel development and was switched to `False` once all real structures landed on `dev`.
3. **Git workflow coordination:** An accidental PR merge directly into `main` had to be reset back to the initial commit so `main` stays clean until `dev` is ready for the final Step 5 merge.

---

## 4. Remaining Work

- **Phase 2 wrap-up:**
  - Complete the peer review swap across pairs (Yitayish ↔ Tewodros, Saron ↔ Selamawit, Natnael ↔ Yakob, Yusra ↔ Melat).
  - Merge `dev` into `main` via Pull Request after final review.
  - Rehearse and deliver the 8–10 minute live presentation.
- **Later phases (beyond Phase 2):**
  - Big-O time/space complexity evaluation and benchmarking on larger datasets.
  - Flask web application and UI reusing the custom Phase 2 data structures.
  - Persistent database integration and user authentication.
