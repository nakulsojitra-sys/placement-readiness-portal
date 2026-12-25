# Placement study notes

## Data Structures
A stack removes the most recently inserted element first. An editor can use a stack for undo. A queue removes the oldest element first and can schedule print jobs.

Breadth-first search explores a graph one distance level at a time using a queue. In an unweighted graph, the first discovery of a vertex gives its shortest distance in edges. Depth-first search follows a branch before backtracking.

A hash table maps keys to buckets. Collisions occur when keys share a bucket. A binary heap keeps its highest-priority element at the root and supports insertion in logarithmic time.

## Algorithms
Binary search requires sorted input. It compares the target with the middle element and discards one half of the remaining range. Its time complexity is O(log n). Merge sort divides a list, sorts both halves and merges them in O(n log n) time.

## Database Management
Normalization reduces redundancy and update anomalies. Separating departments into their own table avoids repeating a department name for every employee. ACID stands for atomicity, consistency, isolation and durability. Atomicity means a transaction completes fully or is rolled back.

SQL WHERE filters rows before grouping. HAVING filters groups after aggregation. Indexes can speed reads while adding storage and write costs.

## Operating Systems
A process has its own address space. Threads in a process share that address space while retaining separate stacks and execution state. Deadlock requires mutual exclusion, hold and wait, no preemption and circular wait.

Round Robin scheduling gives each runnable process a time quantum. A smaller quantum can improve responsiveness but increases context switching overhead. Paging divides virtual memory into fixed-size pages and physical memory into frames.

## Computer Networks
TCP provides a reliable ordered byte stream. UDP sends independent datagrams without guaranteeing delivery or order. DNS resolves names using records such as A and AAAA to find IP addresses. HTTP defines request and response semantics for web endpoints.

## Object Oriented Programming
Encapsulation groups state and behavior and controls access to implementation details. Inheritance can express an is-a relationship. Runtime polymorphism allows an overridden method to be selected by the runtime type of an object.

## Aptitude
Percentage increase equals the change divided by the original value times 100. An increase from 80 to 100 is 25 percent. If one worker completes a task in 10 days and another in 15 days, their combined daily rate is 1/6, so they finish in 6 days.

## HR Interview
The STAR structure describes a situation, task, action and result. When discussing a team conflict, explain the disagreement, your responsibility, the action you took and the outcome. When discussing a weakness, identify a specific area for improvement and explain the steps you are taking.
