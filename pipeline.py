# local imports
import json

from src import model_clients, prompts, extractor, validator, timer

MODEL_NAME = "gpt-5.4"
MAX_RETRIES = 5
PERFORMANCE_RUNS = 100
REGRESSION_THRESHOLD = 1.10 # 10% slower than canonical is considered a regression

def generate_code(task_name: str, markdown_description: str) -> str:
    """Function to generate code based on the task name and markdown description using the OpenAI API."""
    instruction_prompt, user_prompt = prompts.prompt_code_generate(task_name, markdown_description)
    generated_code = model_clients.model_openai(MODEL_NAME, instruction_prompt, user_prompt)
    return generated_code


def validate_and_log(task_name: str, extracted_code: str, test_cases: str, output_file: str, write_mode: str) -> tuple[int, int]:
    """Function to validate the extracted code using the provided test cases and log the results."""
    results, results_passed, results_total = validator.validate_code(extracted_code, test_cases)

    validator.log_results(task_name, results, results_passed, results_total, output_file, write_mode)

    return results_passed, results_total

def main():
    # Load the json file
    with open("data/task_dataset.json", "r") as f:
        task_dataset = json.load(f)

    # Go over the tasks and generate code for each task
    for task in task_dataset:
        
        # --- 1. Get Task Details ---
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
            # print(generated_code)

            # --- 3. Check Generated Code ---
            extracted_code = extractor.extract_code_from_response(generated_code)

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
            continue

        # --- 5. Performance benchmarking ---
        # Canonical solution time
        canonical_solution = task["canonical_solution"]
        canonical_avg_ms = timer.benchmark_code(canonical_solution, task["test_case"], runs=PERFORMANCE_RUNS)
        print(f"BENCHMARK: Canonical solution avg {canonical_avg_ms:.3f}ms over {PERFORMANCE_RUNS} runs")
        
        # Generated solution time
        avg_ms = timer.benchmark_code(extracted_code, task["test_case"], runs=PERFORMANCE_RUNS)
        print(f"BENCHMARK: Generated solution avg {avg_ms:.3f}ms over {PERFORMANCE_RUNS} runs")

        # Calculate relative performance
        relative_performance = (avg_ms / canonical_avg_ms) * 100 if canonical_avg_ms > 0 else float('inf')
        print(f"BENCHMARK: Relative performance of generated code w.r.t canonical solution: {relative_performance:.2f}%\n")

        # --- 6. Accept or Reject ---
        accepted = avg_ms <= canonical_avg_ms * REGRESSION_THRESHOLD
        if accepted:
            print(f"ACCEPTED: Generated code is within acceptable performance range (<= {REGRESSION_THRESHOLD*100:.0f}% of canonical time).\n")
        else:
            print(f"REJECTED: Generated code exceeds acceptable performance range (> {REGRESSION_THRESHOLD*100:.0f}% of canonical time).\n")

        # --- 7. Store Results ---

            

        break




        # for key, value in task.items():
        #     print(f"**{key}**: {str(value)[:50]}...\n")
        # break


if __name__ == "__main__":
    main()