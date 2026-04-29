import timeit

def benchmark_code(extracted_code: str, test_cases: str, runs: int) -> float:
    """Returns average execution time in milliseconds over `runs` repetitions."""
    namespace = {}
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