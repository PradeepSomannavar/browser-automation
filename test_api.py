
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    base_url="https://api.indicstack.ai/v1",
    api_key=os.getenv("INDICSTACK_API_KEY"),
)

# Test 1: Basic chat
print("\n=== BASIC CHAT TEST ===")

try:
    response = client.chat.completions.create(
        model="qwen38-27b",
        messages=[
            {"role": "user", "content": "Reply with API connection successful"}
        ],
    )
    print("PASS:", response.choices[0].message.content)
except Exception as e:
    print("FAIL:", repr(e))


# Test 2: Tool calling
print("\n=== TOOL CALLING TEST ===")

try:
    response = client.chat.completions.create(
        model="qwen38-27b",
        messages=[
            {"role": "user", "content": "Get weather for Bengaluru using the tool."}
        ],
        tools=[
            {
                "type": "function",
                "function": {
                    "name": "get_weather",
                    "description": "Get weather for a city",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "city": {"type": "string"}
                        },
                        "required": ["city"],
                    },
                },
            }
        ],
        tool_choice="auto",
    )
    print("PASS:", response.choices[0].message)
except Exception as e:
    print("FAIL:", repr(e))


# Test 3: Strict JSON Schema
print("\n=== STRUCTURED OUTPUT TEST ===")

try:
    response = client.chat.completions.create(
        model="qwen38-27b",
        messages=[
            {
                "role": "user",
                "content": "Return name Pradeep and age 30."
            }
        ],
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "person",
                "strict": True,
                "schema": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string"},
                        "age": {"type": "integer"}
                    },
                    "required": ["name", "age"],
                    "additionalProperties": False
                }
            }
        }
    )

    print("PASS:", response.choices[0].message.content)

except Exception as e:
    print("FAIL:", repr(e))
