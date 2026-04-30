from math import inf
from typing import List

def validate_code(extracted_code: str, test_cases: str) -> tuple[list[str], int, int]:
    # Set up a namespace for the exec environment, and manual imports for the canonical solutions that use List and inf
    namespace = {
        "__builtins__": __builtins__,
        "List": List,
        "inf": inf,
    }
    exec(extracted_code, namespace)
    namespace["solution"] = namespace["Solution"]()

    results = []
    for line in test_cases.strip().splitlines():
        line = line.strip()
        if line.startswith("assert"):
            try:
                exec(line, namespace)
                results.append(f"- PASS: {line}")
            except AssertionError:
                results.append(f"- FAIL: {line}")
            except Exception as e:
                results.append(f"- ERROR: {line} - {e}")
    
    # Store results in output file
    passed = sum(1 for r in results if r.startswith("- PASS"))
    total = len(results)

    return results, passed, total


def log_results(task_name: str, results: list[str], passed: int, total: int, output_file: str, write_mode: str):
    with open(output_file, write_mode, encoding="utf-8") as f:
        if write_mode == "w":
            f.write(f"## {task_name}\n\n")
        f.write(f"**Result: {passed}/{total} passed**\n\n")
        f.write("\n".join(results))
        f.write("\n\n---\n\n")