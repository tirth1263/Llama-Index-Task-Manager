"""Command-line chat loop for the Task Management Assistant."""

from __future__ import annotations

import argparse
import asyncio

from .agent import build_agent


WELCOME = """
LlamaIndex Task Management Assistant

Available capabilities:
- Duration Analysis: calculate time between two task timestamps
- Task Estimation: estimate completion time for multiple tasks
- Productivity Tracking: calculate tasks per hour and average pace

Example queries:
- If I worked from 09:00 to 17:00 and completed 8 tasks, what was my productivity rate?
- How long will it take to complete 3 tasks that each take 45 minutes?
- Calculate the duration between 09:00 and 17:00

Type 'exit' or 'quit' to stop.
""".strip()


async def chat_loop(verbose: bool = False) -> None:
    agent = build_agent(verbose=verbose)
    print(WELCOME)

    while True:
        user_input = input("\nYou: ").strip()
        if user_input.lower() in {"exit", "quit"}:
            print("Goodbye.")
            return
        if not user_input:
            continue

        response = await agent.run(user_msg=user_input)
        print(f"\nAssistant: {response}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the LlamaIndex task manager agent.")
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Show LlamaIndex reasoning and tool-call traces.",
    )
    args = parser.parse_args()

    asyncio.run(chat_loop(verbose=args.verbose))


if __name__ == "__main__":
    main()
