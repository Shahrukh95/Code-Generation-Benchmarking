

def prompt_code_generate(task_name: str, markdown_description: str) -> tuple[str, str]:
    instruction_prompt = "You are a code generation assistant. Generate code based on the provided task name and markdown description."
    
    user_prompt = f"Task Name: {task_name}\n\nUse the following markdown description to generate code:\n\n{markdown_description}\n\nProvide only the code without any intros or outros. Include a brief header docstring, but do not include any inline comments."
    return instruction_prompt, user_prompt

def prompt_is_code_only(generated_code: str) -> str:
    prompt = f"Is the following generated code without any intros or outros?\n\n{generated_code}\n\nAnswer 'True' if it is, and 'False' otherwise. A docstring at the top of the code does not count as an intro or outro, but any other text does."
    return prompt
