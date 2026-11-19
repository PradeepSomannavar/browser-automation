import asyncio
import os

from dotenv import load_dotenv
from browser_use import Agent, Browser
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.profiles.openai import OpenAIModelProfile
from pydantic_ai.providers.openai import OpenAIProvider

load_dotenv()


async def main():
    api_key = os.getenv("INDICSTACK_API_KEY")

    if not api_key:
        raise ValueError("Missing INDICSTACK_API_KEY in .env")

    # The IndicStack endpoint rejects requests with more than one system message,
    # but browser-use 1.x sends the main prompt plus workspace instructions as
    # separate system messages. This profile makes Pydantic AI merge them into one.
    llm = OpenAIChatModel(
        "qwen38-27b",
        provider=OpenAIProvider(
            api_key=api_key,
            base_url="https://api.indicstack.ai/v1",
        ),
        profile=OpenAIModelProfile(
            openai_chat_supports_allowed_tools=False,
            openai_supports_strict_tool_definition=False,
            openai_chat_supports_multiple_system_messages=False,
        ),
    )

    browser = Browser("chromium")

    agent = Agent(
        task="""
    Open https://www.wikipedia.org/
    Search for Artificial Intelligence.
    Open the article.
    Summarize the introduction in 5 bullet points.
    """,
        llm=llm,
        browser=browser,
        use_vision=False,
    )

    try:
        result = await agent.run()
        print("\n===== FINAL RESULT =====\n")
        print(result.final_result())
    finally:
        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
