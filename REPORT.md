# Automated LLM-Based Code Generation Benchmark

## Introduction

The pipeline is implemented in one `pipeline.py` file. During development I structured the helper functions, such as code extraction, model and prompt definition, timing calculation, etc., in different files. However, since the task specifically requires the code to be in pipeline.py, I merged it all in one file. 

## Approach

The `pipeline.py` file follows 7 sequential steps per task (also mentioned as comments in the code):

**1. Load**: The `task_name` and `markdown_description` are extracted from the task. The key `markdown_description` was preferred over `description` because the former does not have raw HTML tags and is more readable as a prompt for an LLM.

**2. Code Generation**: Using the above information, a system and user prompt is sent to gpt-5.5 with `xhigh` reasoning effort. The user prompt explicitly instructs the model to implement a `class Solution`, wrap the code in a markdown Python code block, include a docstring mentioning the algorithm, and exclude any intros and outros. Through testing, it was found that if the LLM is prompted to mention an algorithm in the docstring, it often generates faster solutions. See `PROMPTS.md` for exact prompt text.

**3. Extract Generated Code**: At this step, a deterministic approach for extracting the generated code was required. Therefore, I used a regex function that finds ` ```python ``` ` code blocks (since the model was instructed to generate a markdown), and extracts the code from the first such code block it finds. Another approach could have been to use 'Structured outputs' with OpenAI. However, it is well documented that using that decreases the output quality to compensate for the strict output format. A simple regex is much more efficient for this purpose. Additionally, if regex fails, the pipeline goes back to the code generation step and then retries the code extraction with regex. This can be repeated up to 5 times before giving up and skipping the task.

**4. Correctness Validation**: This part checks the assert statements in `small_test_cases` (quick sanity check) and then against the full `test_case` suite. Each assert is executed one-by-one in an isolated `exec` namespace so that each failure is recorded instead of stopping at the first error. If any assertion fails, the code is rejected immediately and further benchmarking is skipped.

**5. Performance benchmarking**: If the above passes, the canonical and LLM-generated solutions are timed using `timeit` and averaged over 100 runs. Each run executes the full test case suite. The current 'batched' testing approach is more accurate for this use-case because the algorithm calls in these asserts run in the microsecond range, and per-assertion timing would add time to the `timeit`'s start/stop overhead comparable to the algorithm itself. For such assertion checks, it is probable that we end up measuring the timer itself instead of the algorithm. Running all asserts in a batch and averaging over 100 runs drops the noise significantly.
- `canonical_avg_ms`: The average time of the canonical solution
- `llm_avg_ms`: The average time of the generated solution

**6. Check Performance and Decide**: A solution is accepted only if all assertion tests pass **and** the LLM solution runs within 110% of the canonical solution's time. The regression threshold is set at 10% above the canonical solution time. 

*Reason for 10% threshold*: Each batch of asserts runs in 1-40ms. Normal CPU activity may cause 5-10% variation from one run to the next. A 10% threshold is loose enough to avoid that noise and at the same time, tight enough to catch real slowdowns. An even better approach would be to measure both mean and standard deviation, and reject the generated code only when it's mean is more than 2 standard deviations slower than the canonical time. This would be a statistical approach that adapts to any noise the workload has instead of guessing a threshold percentage.

**7. Store Results**:
The test suite timings, relative performance percentage, reason for accept/reject, and other important information are logged to `results/benchmark_results.json`. The following are the explanations of the keys in that file:

- **`problem_idx`**: Unique task identifier
- **`task_name`**: Name of the problem
- **`small_tests`**: Pass count against the `small_test_cases` field
- **`large_tests`**: Pass count against the full `test_case` suite of 100 assertions
- **`tests_passed`**: `true` only if both small and large suites passed completely
- **`canonical_avg_ms`**: Mean runtime of the canonical solution in milliseconds, averaged over 100 batched runs
- **`llm_avg_ms`**: Mean runtime of the LLM-generated solution in milliseconds, averaged over 100 batched runs
- **`relative_performance_pct`**: The LLM solution's runtime expressed as a percentage of the canonical solution's runtime. A value below 100% means the LLM is faster, a value above 100% means it is slower, and any value above 110% triggers a rejection under the regression threshold.
- **`accepted`**: Final verdict. `true` only if all tests passed **and** `relative_performance_pct ≤ 110`.
- **`reason`**: One line explanation of the accept/reject decision. Reasons are hard-coded in the pipeline, and not LLM generated.

---

## Results

All 5 tasks in the dataset produced correct solutions (100/100 assertions passed). 4 out of 5 were accepted, and 1 was rejected based on performance.

| Task | Canonical (ms) | LLM (ms) | Relative | Accepted |
|---|---|---|---|---|
| Longest Substring Without Repeating Characters | 0.56 | 0.60 | 105.6% | Yes |
| Median of Two Sorted Arrays | 2.01 | 2.51 | 124.9% | No |
| Regular Expression Matching | 1.68 | 0.91 | 54.1% | Yes |
| Container With Most Water | 1.88 | 1.86 | 98.6% | Yes |
| Generate Parentheses | 37.54 | 34.73 | 92.5% | Yes |

**Median of Two Sorted Arrays** was rejected because the LLM solution took 124.9% of the canonical time, exceeding the maximum allowed 110% relative performance percentage.

**Regular Expression Matching** clearly outperforms the canonical at just 54% of the canonical time. This is likely because the LLM hoisted the empty-string base case out of the inner loop.

Other solutions were quite close to the canonical time and were all accepted.

---

## Key Design Decisions

- **100 benchmark runs**: Higher than the assignment's suggested 10 runs. This was to have a more stable average that is less affected by system noise.
- **Isolated exec namespaces**: Each solution is executed in a fresh namespace with 2 explicit imports besides __builtins__: (`List`, `inf`). The explicit imports are required by some of the canonical solutions.