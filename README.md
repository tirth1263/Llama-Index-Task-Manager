# Llama Index Task Manager

[![Python](https://img.shields.io/badge/Python-3.10%2B-1f2937?style=for-the-badge)](https://www.python.org/)
[![LlamaIndex](https://img.shields.io/badge/LlamaIndex-ReAct%20Agent-0f766e?style=for-the-badge)](https://developers.llamaindex.ai/python/framework/)
[![Nebius](https://img.shields.io/badge/Nebius-Qwen3%20235B-c2410c?style=for-the-badge)](https://docs.tokenfactory.nebius.com/)
[![License](https://img.shields.io/badge/License-MIT-d97706?style=for-the-badge)](LICENSE)

A production-minded starter agent built with LlamaIndex and Nebius Token Factory. The project demonstrates how to wire a ReAct-style LlamaIndex agent to custom Python tools, then use those tools for practical task-management workflows such as duration analysis, completion estimation, and productivity tracking.

This is designed to be easy to read, easy to run, and easy to extend. You can use it as a clean base for your own AI assistant, replace the tools with your own domain logic, or turn the CLI flow into a full backend service.

## Live Links

- Repository: [github.com/tirth1263/Llama-Index-Task-Manager](https://github.com/tirth1263/Llama-Index-Task-Manager)
- Website: [tirth1263.github.io/Llama-Index-Task-Manager](https://tirth1263.github.io/Llama-Index-Task-Manager/)

## What This Agent Can Do

- Duration Analysis: calculate the time between two task timestamps, including overnight sessions.
- Task Estimation: estimate total time for batches of tasks, with optional start time and buffer minutes.
- Productivity Tracking: calculate tasks per hour and average minutes per task.
- ReAct Reasoning: uses LlamaIndex's ReAct agent workflow so the model can decide when a tool is needed.
- Nebius Integration: connects to Qwen/Qwen3-235B-A22B through an OpenAI-compatible Nebius endpoint.
- Extensible Tools: the task utilities are plain Python functions wrapped with `FunctionTool.from_defaults()`.

## Tech Stack

- Python 3.10+
- LlamaIndex agent framework
- `llama-index-llms-openai-like` for Nebius' OpenAI-compatible API
- Nebius Token Factory using `Qwen/Qwen3-235B-A22B`
- `python-dotenv` for local environment variables
- Pytest for focused tests
- Static HTML/CSS/JavaScript website for the published project page

## Project Structure

```text
.
+-- main.py
+-- pyproject.toml
+-- requirements.txt
+-- requirements-dev.txt
+-- src/
|   +-- task_manager_agent/
|       +-- agent.py
|       +-- cli.py
|       +-- tools.py
+-- tests/
|   +-- test_tools.py
+-- website/
    +-- index.html
    +-- script.js
    +-- styles.css
```

## Installation

1. Clone the repository:

```bash
git clone https://github.com/tirth1263/Llama-Index-Task-Manager.git
cd Llama-Index-Task-Manager
```

2. Install dependencies:

```bash
# Using pip
pip install -r requirements.txt

# Or using uv
uv pip install -r requirements.txt
```

3. Create a `.env` file in the project root and add your Nebius API key:

```bash
NEBIUS_API_KEY=your_api_key_here
```

Optional configuration:

```bash
NEBIUS_BASE_URL=https://api.tokenfactory.nebius.com/v1/
NEBIUS_MODEL=Qwen/Qwen3-235B-A22B
NEBIUS_CONTEXT_WINDOW=262000
NEBIUS_MAX_TOKENS=1024
NEBIUS_TEMPERATURE=0.2
```

## Usage

Run the agent:

```bash
python main.py
```

The agent starts with a welcome message and shows its available capabilities. You can interact with it by typing task-management questions or commands.

Example queries:

```text
If I worked from 09:00 to 17:00 and completed 8 tasks, what was my productivity rate?
How long will it take to complete 3 tasks that each take 45 minutes?
Calculate the duration between 09:00 and 17:00
Estimate 5 tasks at 35 minutes each starting at 13:15 with a 20 minute buffer.
```

Run with LlamaIndex reasoning traces:

```bash
python main.py --verbose
```

## Example Implementation

This starter implements a Task Management Assistant with three custom tools:

- `calculate_duration(start_time, end_time)`: returns the duration between two timestamps.
- `estimate_completion_time(number_of_tasks, minutes_per_task, start_time=None, break_minutes=0)`: estimates total completion time and optional finish time.
- `calculate_productivity_rate(tasks_completed, start_time, end_time)`: returns tasks per hour and average pace.

The tools live in [`src/task_manager_agent/tools.py`](src/task_manager_agent/tools.py). The ReAct agent is assembled in [`src/task_manager_agent/agent.py`](src/task_manager_agent/agent.py).

## Extending the Agent

To add your own functionality:

1. Create a new Python function with clear type hints and a useful docstring.
2. Add it to the list returned by `build_tools()` in `src/task_manager_agent/tools.py`.
3. Wrap it with `FunctionTool.from_defaults()`.
4. Update the system prompt in `src/task_manager_agent/agent.py` if the new tool changes the assistant's job.

Example:

```python
def prioritize_task(impact: int, urgency: int) -> str:
    """Recommend a priority level from impact and urgency scores."""
    score = impact + urgency
    if score >= 8:
        return "High priority"
    if score >= 5:
        return "Medium priority"
    return "Low priority"
```

Then add it to `build_tools()`:

```python
FunctionTool.from_defaults(fn=prioritize_task)
```

## Testing

Install development dependencies:

```bash
pip install -r requirements-dev.txt
```

Run tests:

```bash
pytest
```

The tests cover deterministic tool behavior without making live API calls.

## Website

The `website/` directory contains a static, deployment-ready project page with an interactive task calculator. It can be hosted by any static platform, including GitHub Pages, Netlify, Vercel, Cloudflare Pages, or the Codex Sites deployment used for this project.

For a quick local preview:

```bash
python -m http.server 8000 -d website
```

## Notes

- Keep your `.env` file private. It is ignored by git.
- The default Nebius endpoint is the current Token Factory OpenAI-compatible API.
- If you use an older Nebius Studio endpoint, set `NEBIUS_BASE_URL` in `.env`.
- The agent uses ReAct prompting, so `is_function_calling_model` is set to `False`; tool execution is handled by LlamaIndex.

## References

- [LlamaIndex agent guide](https://developers.llamaindex.ai/python/framework/understanding/agent/)
- [LlamaIndex FunctionTool documentation](https://developers.llamaindex.ai/python/framework/module_guides/deploying/agents/tools/)
- [LlamaIndex OpenAILike API reference](https://developers.llamaindex.ai/python/framework-api-reference/llms/openai_like/)
- [Nebius Token Factory quickstart](https://docs.tokenfactory.nebius.com/quickstart)

## License

This project is released under the [MIT License](LICENSE).
