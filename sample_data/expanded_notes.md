# Placement study notes

## Data Structures
A stack removes the most recently inserted element first. For example, an editor can push each change onto an undo stack and pop the last change when undo is requested. A queue removes the oldest element first and is useful for a print job scheduler.

Breadth-first search explores a graph one distance level at a time using a queue. In an unweighted graph, the first discovery of a vertex gives its shortest distance in edges. Depth-first search follows a branch before backtracking and can help detect cycles.

A hash table maps keys to buckets using a hash function. Collisions occur when keys share a bucket. A well-distributed hash function and controlled load factor support expected constant-time lookup. A binary heap keeps its highest-priority element at the root and supports insertion in logarithmic time.

## Algorithms
Binary search requires sorted input. It compares the target with the middle element and discards one half of the remaining range. Searching for 7 in [1, 3, 5, 7, 9] first compares 5 and then searches the right half. The time complexity is O(log n).

Merge sort divides a list, sorts both halves and merges them. Each level processes O(n) elements and there are O(log n) levels. Dynamic programming stores solutions to overlapping subproblems. For climbing stairs with steps of one or two, the number of ways to reach step n is the sum of the previous two counts.

## Database Management
Normalization reduces redundancy and update anomalies. If a table repeats a department name for every employee, changing the name requires multiple updates. Separating departments into their own table and referencing them by key reduces repetition.

ACID stands for atomicity, consistency, isolation and durability. Atomicity means a transaction completes fully or is rolled back. Isolation governs how concurrent transactions observe each other. Durability preserves committed changes after a restart.

SQL WHERE filters rows before grouping. HAVING filters groups after aggregation. For example, SELECT department, COUNT(*) FROM employees GROUP BY department HAVING COUNT(*) > 5 returns departments with more than five employees. Indexes can speed reads while adding storage and write costs.

## Operating Systems
A process has its own address space. Threads in a process share that address space while retaining separate stacks and execution state. Shared data may require coordination when multiple threads modify it.

Deadlock requires mutual exclusion, hold and wait, no preemption and circular wait. For example, one process holds a printer and waits for a scanner while another holds the scanner and waits for the printer.

Round Robin scheduling gives each runnable process a time quantum. A smaller quantum can improve responsiveness but increases context switching overhead. Paging divides virtual memory into fixed-size pages and physical memory into frames.

## Computer Networks
TCP provides a reliable ordered byte stream. UDP sends independent datagrams without guaranteeing delivery or order. A file transfer commonly uses TCP, while a latency-sensitive application may choose UDP and handle loss itself.

DNS resolves names using records such as A and AAAA to find IP addresses. The network layer handles logical addressing and routing. The transport layer provides communication between application endpoints.

HTTP defines request and response semantics for web applications. A client can send a GET request to retrieve a resource. The application receives a status code and response headers along with any response body.

## Object Oriented Programming
Encapsulation groups state and behavior and controls access to implementation details. A bank account object can expose a deposit method while keeping its balance private. Inheritance can represent an is-a relationship between a specialized class and its base class.

Runtime polymorphism allows an overridden method to be selected according to the runtime type of an object. For example, different shape objects can implement an area method that a caller invokes through a common interface.

## Aptitude
Percentage increase equals the change divided by the original value times 100. An increase from 80 to 100 is 20 divided by 80 times 100, or 25 percent.

If one worker completes a task in 10 days and another in 15 days, their daily rates sum to 1/10 + 1/15 = 1/6. Working together they finish in 6 days. For a fair die, three of six outcomes are even, so the probability is 1/2.

## HR Interview
The STAR structure describes a situation, task, action and result. When discussing a team conflict, explain the disagreement, your responsibility, the action you took and the outcome. Use a real example and describe what you learned.

For a project introduction, describe the problem, your contribution, a challenge and the result. When discussing a weakness, identify a specific area for improvement and explain the steps you are taking.
