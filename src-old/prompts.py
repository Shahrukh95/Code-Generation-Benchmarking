
def prompt_code_generate(task_name: str, markdown_description: str) -> tuple[str, str]:
    instruction_prompt = "You are a code generation assistant. Generate code based on the provided task name and markdown description."
    
    user_prompt = f"Task Name: {task_name}\n\nGenerate a Python solution for the following problem. Implement the solution as a class named 'Solution'. Wrap the code in a Python markdown code block. Do not write any intros or outros outside the code block. Include a brief docstring at the top of the code mentioning the algorithm you are implementing, but do not include any inline comments.\n\n\n{markdown_description}\n\n"

    return instruction_prompt, user_prompt