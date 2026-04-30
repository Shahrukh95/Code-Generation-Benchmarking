import json
import re
import timeit
from math import inf
from typing import List

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

MODEL_NAME = "gpt-5.5"
MAX_RETRIES = 5
MAX_HTTP_RETRIES = 5
PERFORMANCE_RUNS = 100
REGRESSION_THRESHOLD = 1.10  # 10% slower than canonical is considered a regression

client = OpenAI(max_retries=MAX_HTTP_RETRIES)


# --- Model Client ---
def model_openai(model: str, instructions: str, prompt: str) -> str:
    """Function to interact with OpenAI API and get a response based on the provided model, instructions, and prompt."""
    response = client.responses.create(
        model=model,
        reasoning={"effort": "xhigh"},
        instructions=instructions,
        input=prompt,
    )
    return response.output_text


# --- Prompts ---
def prompt_code_generate(task_name: str, markdown_description: str) -> tuple[str, str]:
    instruction_prompt = "You are a code generation assistant. Generate code based on the provided task name and markdown description."

    user_prompt = f"Task Name: {task_name}\n\nGenerate a Python solution for the following problem. Implement the solution as a class named 'Solution'. Wrap the code in a Python markdown code block. Do not write any intros or outros outside the code block. Include a brief docstring at the top of the code mentioning the algorithm you are implementing, but do not include any inline comments.\n\n\n{markdown_description}\n\n"

    return instruction_prompt, user_prompt


# --- Code Extraction ---
def extract_code_from_response(response: str) -> str | None:
    """Extracts the code from the model's response by looking for Python code blocks in markdown format. If code blocks are found, it returns the first code block as a string. If no code block is found, it returns None."""
    code_blocks = re.findall(r'```python\n(.*?)```', response, re.DOTALL)
    if code_blocks:
        return str(code_blocks[0]).strip()

    return None


# --- Validation ---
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


# --- Performance Benchmarking ---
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


# --- Pipeline Helpers ---
def generate_code(task_name: str, markdown_description: str) -> str:
    """Function to generate code based on the task name and markdown description using the OpenAI API."""
    instruction_prompt, user_prompt = prompt_code_generate(task_name, markdown_description)
    generated_code = model_openai(MODEL_NAME, instruction_prompt, user_prompt)
    return generated_code


def validate_and_log(task_name: str, extracted_code: str, test_cases: str, output_file: str, write_mode: str) -> tuple[int, int]:
    """Function to validate the extracted code using the provided test cases and log the results."""
    results, results_passed, results_total = validate_code(extracted_code, test_cases)

    log_results(task_name, results, results_passed, results_total, output_file, write_mode)

    return results_passed, results_total


def build_result(problem_idx: int, task_name: str, tests_passed: bool, accepted: bool, small_passed: int, small_total: int, large_passed: int, large_total: int, canonical_avg_ms: float, llm_avg_ms: float, relative_performance_pct: float, reason: str) -> dict:
    """Helper function to build a result dictionary for a task."""
    return {
        "problem_idx": problem_idx,
        "task_name": task_name,
        "small_tests": f"{small_passed}/{small_total}" if small_passed is not None else None,
        "large_tests": f"{large_passed}/{large_total}" if large_passed is not None else None,
        "tests_passed": tests_passed,
        "canonical_avg_ms": round(canonical_avg_ms, 4) if canonical_avg_ms is not None else None,
        "llm_avg_ms": round(llm_avg_ms, 4) if llm_avg_ms is not None else None,
        "relative_performance_pct": round(relative_performance_pct, 2) if relative_performance_pct is not None else None,
        "accepted": accepted,
        "reason": reason
    }


# --- Main Pipeline ---
def main():
    benchmark_results = []

    # Load the json file
    with open("data/task_dataset.json", "r") as f:
        task_dataset = json.load(f)

    # Go over the tasks and generate code for each task
    for task in task_dataset:
        # --- 1. Get Task Details ---
        problem_idx = task["problem_idx"]
        task_name = task["task_name"]
        # Use markdown_description because it does not contian raw HTML tags
        markdown_description = task["markdown_description"]


        extracted_code = None
        for attempt_number in range(MAX_RETRIES):
            # --- 2. Generate Code with network retries ---
            print(f"Attempt {attempt_number + 1}/{MAX_RETRIES} generating code for task: {task_name}")
            try:
                generated_code = generate_code(task_name, markdown_description)
            except Exception as e:
                print(f"Exception occured during code generation: {e}. Retrying...\n")
                continue

            # --- 3. Extract Generated Code ---
            extracted_code = extract_code_from_response(generated_code)

            if extracted_code is not None:
                if "class Solution" not in extracted_code:
                    print("Code block found but does not define 'class Solution'. Retrying...\n")
                    extracted_code = None
                    continue
                # Code block found and contains 'class Solution'
                print("Code block successfully extracted from the generated response.\n")
                break

            elif attempt_number < MAX_RETRIES - 1:
                print("Retrying code generation because no code block was found.\n")

        # If all retries fail, skip to the next task
        if extracted_code is None:
            print(f"Max retries reached for this task. Code was either not generated or not found. Moving on to the next task.\n")
            benchmark_results.append(build_result(problem_idx, task_name, None, None, None, None, None, None, None, None, None, "Code generation failed after max retries"))
            continue

        # --- 4. Correctness Validation ---
        # Part 1 - small test cases
        short_tests_passed, short_tests_total = validate_and_log(task_name, extracted_code, task["small_test_cases"], f"results/{task_name}_output.md", write_mode="w")
        print(f"SMALL TESTS: {short_tests_passed}/{short_tests_total} passed")

        # Part 2 - large test cases
        large_tests_passed, large_tests_total = validate_and_log(task_name, extracted_code, task["test_case"], f"results/{task_name}_output.md", write_mode="a")
        print(f"LARGE TESTS: {large_tests_passed}/{large_tests_total} passed\n")

        print(f"Results logged to: results/{task_name}_output.md\n")

        all_passed = (short_tests_passed == short_tests_total) and (large_tests_passed == large_tests_total)
        print(f"ALL TESTS PASSED: {all_passed}\n")

        if not all_passed:
            print(f"FAIL: Code did not pass all test cases. Will not proceed to performance benchmarking. Skipping to the next task.\n")
            benchmark_results.append(build_result(problem_idx, task_name, False, False, short_tests_passed, short_tests_total, large_tests_passed, large_tests_total, None, None, None, "All tests did not pass"))
            continue

        # --- 5. Performance benchmarking ---
        # Canonical solution time
        canonical_solution = task["canonical_solution"]
        canonical_avg_ms = benchmark_code(canonical_solution, task["test_case"], runs=PERFORMANCE_RUNS)
        print(f"BENCHMARK: Canonical solution avg {canonical_avg_ms:.3f}ms over {PERFORMANCE_RUNS} runs")

        # Generated solution time
        avg_ms = benchmark_code(extracted_code, task["test_case"], runs=PERFORMANCE_RUNS)
        print(f"BENCHMARK: Generated solution avg {avg_ms:.3f}ms over {PERFORMANCE_RUNS} runs")

        # Calculate relative performance
        relative_performance = (avg_ms / canonical_avg_ms) * 100 if canonical_avg_ms > 0 else None
        print(f"BENCHMARK: Relative performance of generated code w.r.t canonical solution: {relative_performance:.2f}%\n")

        # --- 6. Check Performance and Decide ---
        is_acceptable_performance = avg_ms <= canonical_avg_ms * REGRESSION_THRESHOLD
        if is_acceptable_performance:
            print(f"ACCEPTED: Generated code is within acceptable performance range (<= {REGRESSION_THRESHOLD*100:.0f}% of canonical time).\n")
        else:
            print(f"REJECTED: Generated code exceeds acceptable performance range (> {REGRESSION_THRESHOLD*100:.0f}% of canonical time).\n")

        # --- 7. Store Results ---
        with open(f"results/optimized_task_{problem_idx}.py", "w", encoding="utf-8") as f:
            f.write(extracted_code)

        performance_reason = "All tests passed and performance within regression threshold" if is_acceptable_performance else "All tests passed but performance of generated code exceeds regression threshold"

        benchmark_results.append(build_result(problem_idx, task_name, True, is_acceptable_performance, short_tests_passed, short_tests_total, large_tests_passed, large_tests_total, canonical_avg_ms, avg_ms, relative_performance, performance_reason))


    # Save benchmark results to a JSON file
    with open("results/benchmark_results.json", "w", encoding="utf-8") as f:
        json.dump(benchmark_results, f, indent=4)
    print("Saved benchmark results to: results/benchmark_results.json")



if __name__ == "__main__":
    main()
