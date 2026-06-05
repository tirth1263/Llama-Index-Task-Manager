"""Agent factory for the LlamaIndex Task Manager Assistant."""

from __future__ import annotations

import os

from dotenv import load_dotenv

from .tools import build_tools


DEFAULT_MODEL = "Qwen/Qwen3-235B-A22B"
DEFAULT_BASE_URL = "https://api.tokenfactory.nebius.com/v1/"

SYSTEM_PROMPT = """You are a Task Management Assistant built with LlamaIndex.
You help users reason about work sessions, task durations, completion estimates,
and productivity rates. Use the available tools whenever the user asks for
time arithmetic, duration analysis, task estimation, or productivity math.
State assumptions clearly when the user gives incomplete time details."""


def _get_required_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(
            f"{name} is missing. Create a .env file and set {name}=your_api_key_here."
        )
    return value


def build_llm():
    """Build a Nebius-backed OpenAI-compatible LLM for LlamaIndex."""

    try:
        from llama_index.llms.openai_like import OpenAILike
    except ImportError as exc:
        raise RuntimeError(
            "The OpenAI-compatible LlamaIndex integration is not installed. "
            "Run 'pip install -r requirements.txt' first."
        ) from exc

    api_key = _get_required_env("NEBIUS_API_KEY")
    return OpenAILike(
        model=os.getenv("NEBIUS_MODEL", DEFAULT_MODEL),
        api_base=os.getenv("NEBIUS_BASE_URL", DEFAULT_BASE_URL),
        api_key=api_key,
        context_window=int(os.getenv("NEBIUS_CONTEXT_WINDOW", "262000")),
        max_tokens=int(os.getenv("NEBIUS_MAX_TOKENS", "1024")),
        temperature=float(os.getenv("NEBIUS_TEMPERATURE", "0.2")),
        is_chat_model=True,
        is_function_calling_model=False,
    )


def build_agent(verbose: bool = False):
    """Create a ReAct agent with custom task-management tools."""

    load_dotenv()

    try:
        from llama_index.core.agent.workflow import ReActAgent
    except ImportError as exc:
        raise RuntimeError(
            "LlamaIndex is not installed. Run 'pip install -r requirements.txt' first."
        ) from exc

    return ReActAgent(
        tools=build_tools(),
        llm=build_llm(),
        system_prompt=SYSTEM_PROMPT,
        verbose=verbose,
    )
