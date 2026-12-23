# UniDorm --- Phase 3 Report

## Integration, Theoretical Complexity, and Experimental Performance Analysis

**Project:** University Dormitory Placement and Management System\
**Phase:** 3 --- Integration and Analysis\
**Date:** December 2026

------------------------------------------------------------------------

## 1. Introduction

UniDorm is a university dormitory placement and management prototype
designed to organize student records, room information, priority-based
allocation, check-in requests, and issued dormitory items. The project
applies custom data structures and algorithms to practical management
tasks and provides both a command-line interface and a Flask-based web
interface.

The objectives of Phase 3 are to integrate the implemented components,
evaluate their correctness, analyze their theoretical complexity, and
measure their practical execution time at increasing input sizes.

## 2. System Architecture and Integration

The project is organized into the following modules:

  -----------------------------------------------------------------------
  Module                              Responsibility
  ----------------------------------- -----------------------------------
  `records/`                          Student and room models, CSV
                                      loading, check-in and item
                                      management

  `structures/`                       Custom Dynamic Array, Linked List,
                                      Circular Queue, Max Heap, and Hash
                                      Table

  `algorithms/`                       Room allocation, Merge Sort, Linear
                                      Search, and Binary Search

  `main.py`                           Command-line application

  `app.py`                            Flask web interface

  `data/`                             Sample student and room CSV files

  `tests/`                            Automated unit tests
  -----------------------------------------------------------------------

The system loads student and room records from CSV files. The custom
structures hold and organize the records. Algorithms then support
sorting, searching, allocation, and check-in workflows. Users interact
with the system through the CLI or Flask interface.

## 3. Data Structures and Their Uses

  -----------------------------------------------------------------------
  Data structure          Use in UniDorm          Important operations
  ----------------------- ----------------------- -----------------------
  Dynamic Array           Student and room        Append, indexed access,
                          collections, waiting    insert, remove
                          lists, checked-in       
                          records                 

  Linked List             Issued dormitory item   Add, find, remove
                          records                 

  Circular Queue          Check-in requests       Enqueue, dequeue, peek

  Max Heap                Processing students by  Push, pop, peek
                          allocation priority     

  Hash Table              Student indexes,        Put, get, contains,
                          allocation assignments, remove
                          check-in status         
  -----------------------------------------------------------------------

Different structures are used because the system has different access
and processing requirements. A queue preserves arrival order, a heap
retrieves the highest-priority student, and a hash table supports
expected constant-time key lookup.

## 4. Algorithms and Their Uses

-   **Merge Sort:** Orders student and room records. The implementation
    is stable and returns a new Dynamic Array.
-   **Linear Search:** Checks records sequentially when an ordered index
    is not required.
-   **Binary Search:** Searches a collection that is already sorted
    using the same key.
-   **Heap operations:** Retrieve students in priority order during
    allocation.
-   **Hashing:** Supports student, assignment, and check-in status
    lookup.

A key distinction in the application is that Binary Search itself is
`O(log n)`, but the room-search menu sorts the room collection before
searching. Therefore, the complete sort-then-search action is
`O(n log n)`.

## 5. Theoretical Complexity Analysis

Let: - `n` = number of students or records, - `r` = number of rooms, -
`w` = number of students on the waiting list, - `m` = number of
issued-item records, - `c` = fixed Circular Queue capacity.

### 5.1 Data structure operations

  -------------------------------------------------------------------------
  Structure / operation               Time complexity Explanation
  ---------------------- ---------------------------- ---------------------
  Dynamic Array indexed                        `O(1)` Direct access by
  access                                              index

  Dynamic Array append       `O(1)` amortized; `O(n)` Occasional resizing
                                           worst case copies elements

  Dynamic Array                                `O(n)` Elements may need
  insert/remove                                       shifting

  Linked List add at                           `O(1)` Tail pointer is
  tail                                                maintained

  Linked List                                  `O(n)` May traverse the
  find/remove                                         nodes

  Circular Queue                               `O(1)` Circular index
  enqueue/dequeue                                     updates

  Max Heap push/pop                        `O(log n)` Sift-up or sift-down
                                                      through heap height

  Max Heap peek                                `O(1)` Root contains the
                                                      maximum-priority item

  Hash Table                  `O(1)` expected; `O(n)` Depends on hashing
  lookup/insert/remove                     worst case and collision
                                                      distribution
  -------------------------------------------------------------------------

### 5.2 Algorithm operations

  Algorithm / operation                            Time complexity   Auxiliary space
  ------------------------------ --------------------------------- -----------------
  Merge Sort                                          `O(n log n)`            `O(n)`
  Linear Search                                  `O(n)` worst case            `O(1)`
  Binary Search on sorted data                          `O(log n)`            `O(1)`
  Room allocation                  Expected `O(n log n + r log r)`        `O(n + r)`

### 5.3 Allocation complexity

The allocation process sorts the rooms, inserts students into a Max
Heap, repeatedly extracts the highest-priority student, and stores
assignments in a Hash Table. The room pointer advances through the
sorted rooms rather than restarting the scan for each student.

The resulting expected time complexity is:

`O(r log r + n log n)`

This assumes expected constant-time Hash Table operations and
bounded-length student identifiers. The auxiliary storage for the heap,
assignments, waiting list, and sorted room collection is linear in the
number of students and rooms.

## 6. Check-in and Issued-item Operations

The check-in manager combines several structures:

-   Hash Table for student status and assignment verification.
-   Circular Queue for pending check-in requests.
-   Dynamic Array for checked-in student identifiers.
-   Linked List for issued items.

Representative complexities include:

  -----------------------------------------------------------------------
  Operation                                                 Expected time
  ------------------------------ ----------------------------------------
  Verify placement / retrieve                             `O(1)` expected
  status                         

  Request check-in                                        `O(1)` expected

  Process next queued student                            `O(1)` amortized

  Issue a new item                  `O(m)` to check for an existing item,
                                                    then `O(1)` insertion

  Find or return an item                                           `O(m)`

  Get occupancy                                                    `O(r)`

  Cancel check-in                          `O(q)` for a queue of size `q`

  Checkout                                `O(m + k)` for issued items and
                                                       checked-in records
  -----------------------------------------------------------------------

These complexities describe the supplied implementation, not an
idealized alternative design.

## 7. Experimental Methodology

The project includes `experimental_analysis.py` to measure execution
time for the custom data structures and algorithms.

The benchmark configuration is:

-   Input sizes: 100, 500, 1,000, 2,000, and 5,000.
-   Repetitions: five per experiment.
-   Timer: Python `time.perf_counter()`.
-   Summary statistic: median elapsed time.
-   Output: CSV file and performance graphs.

The experiments cover Dynamic Array append, Linked List insertion and
search, Circular Queue operations, Max Heap operations, Hash Table
insertion and lookup, Merge Sort, Linear Search, Binary Search,
sort-plus-Binary-Search, and room allocation.

The CSV output is saved as `results/phase3_timings.csv`. The graphs are
saved as `results/algorithm_timings.png` and
`results/data_structure_timings.png`.

**Measurement qualification:** In the current benchmark script, the
Circular Queue dequeue measurement includes queue construction and
enqueueing before dequeueing. The Max Heap pop measurement includes heap
construction and insertion before popping. These two values should
therefore be described as combined batch timings, not isolated
dequeue-only or pop-only timings.

## 8. Experimental Results

The benchmark produces measured values on the computer and Python
environment where it is run. The CSV file is the source of truth for the
numerical results.

**Insert the measured values from `results/phase3_timings.csv` here
before final submission. Do not replace missing measurements with
estimated or invented values.**

    Input size Operation          Median time (ms)
  ------------ ---------------- ------------------
           100 See CSV output                  ---
           500 See CSV output                  ---
         1,000 See CSV output                  ---
         2,000 See CSV output                  ---
         5,000 See CSV output                  ---

Include the generated algorithm and data-structure graphs when
presenting the experimental results.

## 9. Theoretical and Experimental Comparison

The expected growth patterns are:

-   Queue operations and expected Hash Table lookups should remain
    approximately constant per operation under normal conditions.
-   Heap operations and Binary Search should grow logarithmically.
-   Linear Search and Linked List search should grow linearly in the
    worst case.
-   Merge Sort should follow `O(n log n)` growth.
-   Allocation combines sorting and heap processing and is expected to
    grow approximately with `n log n + r log r`.

Actual measured times can differ because of interpreter overhead, memory
allocation, resizing, input distribution, machine performance, and timer
resolution. The graphs should be interpreted as observations from the
tested environment, not universal guarantees.

## 10. Testing and Correctness

The project's existing automated test suite was reported to pass 126
tests using:

`python -m unittest discover -s tests -v`

The tests cover data structures, algorithms, records, CSV loading,
allocation, and check-in behavior. Passing tests provide evidence that
the tested cases behave as expected; they do not prove that every
possible input or deployment scenario is error-free.

## 11. Limitations and Future Improvements

Current prototype limitations include:

-   Sample CSV files are used instead of a live university database.
-   The application is a prototype and requires production deployment,
    security, and operational hardening.
-   The Circular Queue uses a fixed capacity.
-   Hash Table worst-case performance can degrade under heavy
    collisions.
-   Experimental measurements depend on the local machine and runtime
    environment.
-   The current benchmark combines setup with two removal measurements
    as described in the methodology.

Possible improvements include persistent database integration,
authentication and role-based access, deployment hardening, larger and
more varied benchmark datasets, memory-usage measurement, and isolated
timing of individual operations.

## 12. Conclusion

UniDorm integrates custom data structures and algorithms into a
practical dormitory management prototype. The project demonstrates how
Dynamic Arrays, Linked Lists, Circular Queues, Max Heaps, and Hash
Tables can support record management, priority-based allocation,
check-in, and item tracking.

The theoretical analysis explains the expected growth of important
operations, while the experimental benchmark provides measured execution
times for the tested input sizes. Together with automated tests and the
Flask interface, these components demonstrate the integration and
evaluation work completed in Phase 3.

------------------------------------------------------------------------

**Final submission check:** Populate Section 8 with the actual CSV
measurements and include both generated graphs before submitting the
report.
