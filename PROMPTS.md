# Prompts Used for LLM Code Generation

The pipeline uses two types of prompt roles namely, `system` and `user` prompts.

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

Where `{task_name}` and `{markdown_description}` are populated per task from the JSON dataset at runtime.

---

## Description of 'User Prompt':

- The instruction to use a 'Python markdown code block' was included so that the regex extractor can deterministically extract the generated solution.
- The class must be explicitly named 'Solution' because the dataset's `small_test_cases` instantiates it as `Solution()`, and every assertion in `test_case` references `solution.<method>(...)`. These are baked into the dataset and executed as-is.
- The prohibition on intros/outros ensures that the response contains only code block/s for the regex to extract.
- The docstring requirement encourages the model to state its algorithmic approach before generating the code. This often leads to faster solutions.
- Inline comments are suppressed to keep the generated code concise.
