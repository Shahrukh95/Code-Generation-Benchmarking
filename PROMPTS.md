# Prompts Used for LLM Code Generation

The pipeline uses a two-part prompt structure (system instruction + user message) via the OpenAI Responses API.

---

## System Instruction Prompt

```
You are a code generation assistant. Generate code based on the provided task name and markdown description.
```

---

## User Prompt Template

```
Task Name: {task_name}

Generate a Python solution for the following problem. Implement the solution as a class named 'Solution'. Wrap the code in a Python markdown code block. Do not write any intros or outros outside the code block. Include a brief docstring at the top of the code mentioning the algorithm you are implementing, but do not include any inline comments.


{markdown_description}
```

Where `{task_name}` and `{markdown_description}` are populated per task from the dataset JSON at runtime.

---

## Design Notes

- The instruction to use `class Solution` is explicit so that the extractor can reliably detect and validate the presence of the class.
- The prohibition on intros/outros ensures the response contains only a single fenced code block, making extraction deterministic.
- The docstring requirement encourages the model to state its algorithmic approach, which aids readability of the saved `optimized_task_N.py` files.
- Inline comments are suppressed to keep the generated code clean and concise.
