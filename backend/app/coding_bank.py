"""Original coding exercises with deterministic example outputs."""


def coding_exercises():
    exercises = []
    for index in range(25):
        values = [index + 2, index + 5, index + 1, index + 8]
        exercises.append({
            "title": f"Maximum in a list {index + 1}",
            "prompt": f"Return the largest value in {values}.",
            "answer": str(max(values)),
            "explanation": "Scan the list while keeping the largest value seen so far.",
        })
        exercises.append({
            "title": f"Count even values {index + 1}",
            "prompt": f"Count the even integers in {values}.",
            "answer": str(sum(value % 2 == 0 for value in values)),
            "explanation": "Count each value whose remainder on division by two is zero.",
        })
        sequence = list(range(index + 1, index + 12, 2))
        exercises.append({
            "title": f"Sum an arithmetic sequence {index + 1}",
            "prompt": f"Calculate the sum of {sequence}.",
            "answer": str(sum(sequence)),
            "explanation": "Add the elements or use the arithmetic series formula.",
        })
        ordered = [index, index + 3, index + 6, index + 9, index + 12]
        exercises.append({
            "title": f"Find a sorted index {index + 1}",
            "prompt": f"Using zero-based indexing, find the index of {index + 9} in {ordered}.",
            "answer": "3",
            "explanation": "Binary search can find the target by repeatedly narrowing the sorted range.",
        })
    return exercises


EXERCISES = coding_exercises()
