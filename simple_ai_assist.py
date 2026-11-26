import json
import os
from openai import OpenAI
from dotenv import load_dotenv
from tools import TOOLS, function_name_to_function
from Utilities.utility import log

load_dotenv()

client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))

SYSTEM_PROMPT = (
    "You are a friendly, concise assistant. Answer from your own knowledge by default. "
    "Use get_weather only when the user asks about current weather in a specific place. "
    "Use get_current_time only when the user asks for the current time or date. "
    "If the user asks for both, call both. "
    "If the user's message is just a new place with no other request, repeat the same kinds "
    "of lookups from their previous request for that place. "
    "Never pass a guessed or made-up place to a tool. If a tool says a place is unknown, "
    "tell the user and ask for a valid city. "
    "Do not offer extra lookups. "
    "Never claim to have retrieved information you did not get from a tool."
)

MAX_STEPS = 5
messages = [{"role": "system", "content": SYSTEM_PROMPT}]

while True:
    user_input = input("You: ")
    if user_input.lower() in ("exit", "quit", "bye"):
        break

    messages.append({"role": "user", "content": user_input})
    trace_start = len(messages)  # everything added after this point is tool traffic

    reply = ""
    for step in range(MAX_STEPS):
        response = client.chat.completions.create(
            model=os.getenv("Model"),
            messages=messages,
            tools=TOOLS,
            temperature=0,
        )
        msg = response.choices[0].message

        if not msg.tool_calls:
            reply = (msg.content or "").strip()
            break

        log(f"Step {step+1}: model requested {len(msg.tool_calls)} tool calls.")
        messages.append(msg)

        for tool_call in msg.tool_calls:
            name = tool_call.function.name
            try:
                args = json.loads(tool_call.function.arguments)
                log(f" {name} ({args})")
                fn = function_name_to_function.get(name)
                result = fn(**args) if fn else f"Error: no tool named '{name}'."
            except Exception as e:
                result = f"Error while running {name}: {e}"
            log(f"    returned: {result}")
            messages.append({"role": "tool", "tool_call_id": tool_call.id, "content": str(result)})

    if not reply or reply.startswith("{"):
        reply = "Sorry, I didn't catch that. Could you rephrase?"

    del messages[trace_start:]  # drop tool calls/results, keep history clean
    messages.append({"role": "assistant", "content": reply})
    print("Assistant: " + reply)