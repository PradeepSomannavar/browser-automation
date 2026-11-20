"""Browser automation agent: give it an instruction in plain English.

One-shot:
    python main.py "Open https://news.ycombinator.com and list the top 5 stories"

Interactive (browser stays open, type 'exit' to quit):
    python main.py
"""

import argparse
import asyncio
import os

from dotenv import load_dotenv
from browser_use import Agent, Browser
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.profiles.openai import OpenAIModelProfile
from pydantic_ai.providers.openai import OpenAIProvider

load_dotenv()

MODEL = os.getenv("BROWSER_USE_MODEL", "qwen38-27b")
BASE_URL = os.getenv("BROWSER_USE_BASE_URL", "https://api.indicstack.ai/v1")
AGENT_GUIDANCE = """
Work toward the user's goal, not just the next browser action. After each
important action, inspect the page and verify that it succeeded before
continuing. If something fails, try a reasonable recovery; if blocked or
uncertain, stop and explain what happened.

Never perform a consequential action such as sending a message, submitting a
final application/order/payment, purchasing, deleting, or publishing without
first asking the user for explicit confirmation. Stop immediately before that
action and describe what is about to happen. Do not claim an action succeeded
unless the page provides evidence that it did.
"""


def build_llm() -> OpenAIChatModel:
    api_key = os.getenv("INDICSTACK_API_KEY")
    if not api_key:
        raise ValueError("Missing INDICSTACK_API_KEY in .env")

    # IndicStack rejects requests with more than one system message, but
    # browser-use sends two (agent prompt + workspace instructions). This
    # profile makes Pydantic AI merge them into one.
    return OpenAIChatModel(
        MODEL,
        provider=OpenAIProvider(api_key=api_key, base_url=BASE_URL),
        profile=OpenAIModelProfile(
            openai_chat_supports_allowed_tools=False,
            openai_supports_strict_tool_definition=False,
            openai_chat_supports_multiple_system_messages=False,
        ),
    )


async def run_agent(agent: Agent, *, max_steps: int, timeout: float) -> bool:
    result = await agent.run(max_steps=max_steps, timeout=timeout)
    answer = result.final_result()

    print("\n===== RESULT =====\n")
    print(answer if answer else "The agent could not complete the task.")
    return answer is not None


async def main() -> int:
    parser = argparse.ArgumentParser(description="Run a browser automation task.")
    parser.add_argument("task", nargs="*", help="What the agent should do")
    parser.add_argument("--max-steps", type=int, default=20, help="Maximum agent steps per instruction (default: 20)")
    parser.add_argument("--timeout", type=float, default=300, help="Task timeout in seconds (default: 300)")
    args = parser.parse_args()
    if args.max_steps < 1:
        parser.error("--max-steps must be at least 1")
    if args.timeout <= 0:
        parser.error("--timeout must be greater than 0")
    task = " ".join(args.task).strip()

    llm = build_llm()
    # Attach to the user's already-open Chrome so its tabs and sign-in session
    # are available to the agent.
    browser = Browser("chrome", keep_alive=True)

    try:
        if task:
            agent = Agent(
                task=task,
                llm=llm,
                browser=browser,
                use_vision=False,
                extend_system_message=AGENT_GUIDANCE,
            )
            try:
                ok = await run_agent(agent, max_steps=args.max_steps, timeout=args.timeout)
            except Exception as exc:
                print(f"Task failed: {exc}")
                return 1
            return 0 if ok else 1

        print("Type an instruction for the agent ('exit' to quit).")
        agent: Agent | None = None
        while True:
            try:
                task = input("\n> ").strip()
            except EOFError:
                break
            if task.lower() in {"exit", "quit"}:
                break
            if not task:
                continue
            if agent is None:
                agent = Agent(
                    task=task,
                    llm=llm,
                    browser=browser,
                    use_vision=False,
                    extend_system_message=AGENT_GUIDANCE,
                )
            else:
                agent.add_new_task(task)  # continue in the same tab/conversation
            try:
                await run_agent(agent, max_steps=args.max_steps, timeout=args.timeout)
            except Exception as exc:
                print(f"Task failed: {exc}")
        return 0
    finally:
        await browser.close()


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
