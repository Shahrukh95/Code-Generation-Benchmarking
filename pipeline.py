# local imports
import json

from src import model_clients, prompts, extractor, validator

MODEL_NAME = "gpt-5.4"
MAX_RETRIES = 5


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
        is_code_only = False

        # --- 1. Get Task Details ---
        task_name = task["task_name"]
        # Use markdown_description because it does not contian raw HTML, and is more readable as a prompt for an LLM
        markdown_description = task["markdown_description"]
        
        for attempt_number in range(MAX_RETRIES):
            # --- 2. Generate Code with network retries ---
            print(f"Generating code for task: {task_name}")
            generated_code = generate_code(task_name, markdown_description)
            print(generated_code)

            # --- 3. Check Generated Code ---
            extracted_code = extractor.extract_code_from_response(generated_code)
            is_code_found = extracted_code is not None

            print(f"CHECK: Is code found in the generated response: {is_code_found}\n")

            if is_code_found:
                # --- 4. Correctness Validation ---
                # Part 1 - small test cases                
                short_tests_passed, short_tests_total = validate_and_log(task_name, extracted_code, task["small_test_cases"], f"results/{task_name}_output.md", write_mode="w")
                print(f"SMALL TESTS: {short_tests_passed}/{short_tests_total} passed")

                # Part 2 - large test cases
                large_tests_passed, large_tests_total = validate_and_log(task_name, extracted_code, task["test_case"], f"results/{task_name}_output.md", write_mode="a")
                print(f"LARGE TESTS: {large_tests_passed}/{large_tests_total} passed\n")

                print(f"Results logged to: results/{task_name}_output.md\n")

            elif attempt_number == MAX_RETRIES - 1:
                print(f"Max retries reached for this task. Code was either not generated or not found. Moving on to the next task.\n")
            else:
                print(f"Retrying code generation because no code block was found in the generated response.\n")
            


            # --- 5. Performance benchmarking ---


            # --- 6. Accpet or Reject ---


            # --- 7. Store Results ---

            

            break



        break



        # for key, value in task.items():
        #     print(f"**{key}**: {str(value)[:50]}...\n")
        # break


if __name__ == "__main__":
    main()