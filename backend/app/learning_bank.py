"""Original placement practice questions with explanations."""

QUESTIONS = [
    ("Data Structures", "Which structure follows LIFO?", ["Queue", "Stack", "Heap", "Graph"], 1, "A stack removes the most recently added item first."),
    ("Data Structures", "Which traversal finds shortest paths in an unweighted graph?", ["DFS", "BFS", "Inorder", "Preorder"], 1, "BFS visits vertices in increasing distance from the start."),
    ("Data Structures", "What is the worst-case search time in an unsorted array?", ["O(1)", "O(log n)", "O(n)", "O(n log n)"], 2, "A linear scan may inspect every element."),
    ("Algorithms", "What condition does binary search require?", ["Sorted input", "Unique values", "A graph", "Constant memory"], 0, "Binary search uses ordering to discard half of the search range."),
    ("Algorithms", "What is the time complexity of merge sort?", ["O(n²)", "O(log n)", "O(n log n)", "O(1)"], 2, "Each of log n levels merges a total of n elements."),
    ("Algorithms", "What does dynamic programming commonly reuse?", ["Random inputs", "Solved subproblems", "Memory addresses", "Sorted keys"], 1, "It stores results of overlapping subproblems."),
    ("Database Management", "Which ACID property isolates concurrent transactions?", ["Atomicity", "Consistency", "Isolation", "Durability"], 2, "Isolation controls the effects concurrent transactions can observe."),
    ("Database Management", "Which normal form removes transitive dependencies of non-key attributes?", ["1NF", "2NF", "3NF", "None"], 2, "Third normal form addresses transitive dependencies on keys."),
    ("Database Management", "Which SQL clause filters groups after aggregation?", ["WHERE", "HAVING", "ORDER BY", "SELECT"], 1, "HAVING applies conditions to grouped results."),
    ("Operating Systems", "What do threads in the same process normally share?", ["Program counters", "Stacks", "Address space", "Registers"], 2, "Threads share the process address space while keeping separate execution state."),
    ("Operating Systems", "Which scheduling method uses a time quantum?", ["FCFS", "Round Robin", "SJF", "Batch"], 1, "Round Robin rotates runnable processes after a time slice."),
    ("Operating Systems", "Which is a necessary condition for deadlock?", ["Circular wait", "Unlimited resources", "No waiting", "Single process"], 0, "Circular wait is one of the four necessary deadlock conditions."),
    ("Computer Networks", "Which transport protocol provides an ordered byte stream?", ["UDP", "TCP", "IP", "DNS"], 1, "TCP provides reliable ordered byte delivery."),
    ("Computer Networks", "What does DNS commonly resolve?", ["Ports to processes", "Names to IP addresses", "Frames to packets", "Bytes to bits"], 1, "DNS records can map domain names to IP addresses."),
    ("Computer Networks", "Which OSI layer handles logical addressing and routing?", ["Physical", "Network", "Session", "Presentation"], 1, "The network layer routes packets between networks."),
    ("Object Oriented Programming", "What is encapsulation?", ["Combining state and behavior with controlled access", "Duplicating code", "Sorting objects", "Allocating threads"], 0, "Encapsulation groups state and behavior and controls access to implementation details."),
    ("Object Oriented Programming", "What is runtime polymorphism?", ["Selecting an overridden method at runtime", "Creating a variable", "Using a loop", "Declaring a constant"], 0, "Dynamic dispatch selects the implementation using the runtime object type."),
    ("Object Oriented Programming", "What does inheritance commonly model?", ["An is-a relationship", "A time interval", "A database join", "A queue"], 0, "Inheritance can express a specialized type derived from a base type."),
    ("Aptitude", "A price rises from 80 to 100. What is the percentage increase?", ["20%", "25%", "80%", "12.5%"], 1, "The increase is 20 divided by the original 80, or 25%."),
    ("Aptitude", "Two workers finish a task in 10 and 15 days separately. Together how long?", ["5 days", "6 days", "12 days", "25 days"], 1, "Their daily rates sum to 1/10 + 1/15 = 1/6."),
    ("Aptitude", "A fair die is rolled once. What is the probability of an even result?", ["1/6", "1/3", "1/2", "2/3"], 2, "Three of six equally likely outcomes are even."),
    ("HR Interview", "Which approach structures a behavioral interview answer?", ["STAR", "FIFO", "ACID", "BFS"], 0, "STAR organizes the situation, task, action and result."),
    ("HR Interview", "What makes a project example useful in an interview?", ["Only listing tools", "Explaining your action and outcome", "Avoiding details", "Claiming all team work"], 1, "Describe your own contribution and the resulting outcome."),
    ("HR Interview", "How should you discuss a past mistake?", ["Blame a teammate", "Hide the result", "Describe learning and corrective action", "Change the subject"], 2, "A specific mistake and lesson demonstrate reflection."),
]


from app.extended_questions import EXTRA_QUESTIONS

QUESTIONS.extend(EXTRA_QUESTIONS)


def public_bank(topic: str) -> list[dict]:
    return [
        {"id": index, "topic": entry[0], "question": entry[1], "options": entry[2]}
        for index, entry in enumerate(QUESTIONS)
        if entry[0] == topic
    ]


def add_aptitude_practice() -> None:
    for index in range(100):
        original = 40 + index * 5
        increase = 10 + (index % 5) * 5
        answer = original * (1 + increase / 100)
        choices = [answer, answer + original * 0.05, answer - original * 0.05, answer + original * 0.10]
        rotation = index % 4
        choices = choices[rotation:] + choices[:rotation]
        correct = (-rotation) % 4
        QUESTIONS.append((
            "Aptitude",
            f"A component costs {original} units. Its price rises by {increase}%. What is the new price?",
            [f"{value:g} units" for value in choices],
            correct,
            f"Multiply {original} by 1 + {increase}/100 to get {answer:g} units.",
        ))
    for index in range(100):
        first = 4 + index
        second = first * 2
        answer = first * 2 / 3
        rotation = index % 4
        choices = [answer, answer * 2, first, second]
        choices = choices[rotation:] + choices[:rotation]
        QUESTIONS.append((
            "Aptitude",
            f"Two workers take {first} and {second} days separately. How many days do they need together?",
            [f"{value:.4g} days" for value in choices],
            (-rotation) % 4,
            f"Add daily rates 1/{first} and 1/{second}, then take the reciprocal to get {answer:.4g} days.",
        ))


add_aptitude_practice()
