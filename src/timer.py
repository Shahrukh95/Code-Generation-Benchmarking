import timeit
from math import inf
from typing import List

def benchmark_code(extracted_code: str, test_cases: str, runs: int) -> float:
    """Returns average execution time in milliseconds over `runs` repetitions."""
    # Set up a namespace for the exec environment, and manual imports for the canonical solutions that use List and inf
    namespace = {
        "__builtins__": __builtins__,
        "List": List,
        "inf": inf,
    }
    exec(extracted_code, namespace)
    namespace["solution"] = namespace["Solution"]()

    # Collect only assert statements as the workload to time
    assert_statements = [
        line.strip() for line in test_cases.strip().splitlines()
        if line.strip().startswith("assert")
    ]
    combined_code = "\n".join(assert_statements)

    elapsed_time = timeit.timeit(
        stmt=lambda: exec(combined_code, namespace),
        number=runs
    )

    average_ms = (elapsed_time / runs) * 1000
    return average_ms