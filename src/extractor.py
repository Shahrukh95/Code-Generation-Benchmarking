import re

def extract_code_from_response(response: str) -> str | None:
    """Extracts the code from the model's response by looking for Python code blocks in markdown format. If code blocks are found, it returns the first code block as a string. If no code block is found, it returns None."""
    code_blocks = re.findall(r'```python\n(.*?)```', response, re.DOTALL)
    if code_blocks:        
        return str(code_blocks[0]).strip()

    return None
