# local imports
import json

from src import model_clients, prompts, extractor

MODEL_NAME = "gpt-5.4"
MAX_RETRIES = 5


def generate_code(task_name: str, markdown_description: str) -> str:
    """Function to generate code based on the task name and markdown description using the OpenAI API."""
    instruction_prompt, user_prompt = prompts.prompt_code_generate(task_name, markdown_description)
    generated_code = model_clients.model_openai(MODEL_NAME, instruction_prompt, user_prompt)
    return generated_code

def check_code_only(generated_code: str) -> bool:
    """Function to check if the generated code is only code without any intros or outros using the OpenAI API."""
    check_prompt = prompts.prompt_is_code_only(generated_code)
    is_code_only = model_clients.model_is_code_only(MODEL_NAME, check_prompt)
    return is_code_only


def main():
    # 1. load the json file
    with open("data/task_dataset.json", "r") as f:
        task_dataset = json.load(f)

    # 2. Go over the tasks and generate code for each task
    for task in task_dataset:
        is_code_only = False

        # --- Get Task Details ---
        task_name = task["task_name"]
        # Use markdown_description because it does not contian raw HTML, and is more readable as a prompt for an LLM
        markdown_description = task["markdown_description"]
        
        for attempt_number in range(MAX_RETRIES):
            # --- Generate Code with retries (could also use tenacity) ---
            print(f"Generating code for task: {task_name}")
            generated_code = generate_code(task_name, markdown_description)
            print(generated_code)

            # -- Check Generated Code ---
            extracted_code = extractor.extract_code_from_response(generated_code)
            is_code_found = extracted_code is not None

            print(f"CHECK: Is code found in the generated response? {is_code_found}\n")

            if is_code_found:
                break
            elif attempt_number == MAX_RETRIES - 1:
                print(f"Max retries reached for this task. Code was either not generated or not found. Moving on to the next task.\n")
            else:
                print(f"Retrying code generation because no code block was found in the generated response.\n")
            
            # --- Correctness Validation ---


            # --- Performance benchmarking ---


            # --- Accpet or Reject ---


            # --- Store Results ---

            





        break



        # for key, value in task.items():
        #     print(f"**{key}**: {str(value)[:50]}...\n")
        # break


if __name__ == "__main__":
    main()