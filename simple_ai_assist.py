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
    "If user asks a question that might be answered by the knowledge base, use search_knowledge_base to find relevant information. "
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
        stream = client.chat.completions.create(
            model=os.getenv("Model"),
            messages=messages,
            tools=TOOLS,
            temperature=0,
            stream=True,
        )

        content = ""
        tool_calls = {}  # index -> {"id", "name", "arguments"}
 
        for chunk in stream:
            if not chunk.choices:
                continue
            delta = chunk.choices[0].delta

            # non-tool path: print text live
            if delta.content:
                if not content:
                    print("Assistant: ", end="", flush=True)
                content += delta.content
                print(delta.content, end="", flush=True)

            # tool path: accumulate fragments by index
            for tc in delta.tool_calls or []:
                slot = tool_calls.setdefault(tc.index, {"id": "", "name": "", "arguments": ""})
                if tc.id:
                    slot["id"] = tc.id
                if tc.function:
                    if tc.function.name:
                        slot["name"] += tc.function.name
                    if tc.function.arguments:
                        slot["arguments"] += tc.function.arguments

        if content:
            print()  # newline after streamed text

        calls = [tool_calls[i] for i in sorted(tool_calls)]

        # no tools requested, so the streamed text is the final answer
        if not calls:
            reply = content.strip()
            break

        log(f"Step {step+1}: model requested {len(calls)} tool calls.")
        messages.append({
            "role": "assistant",
            "content": content or None,
            "tool_calls": [
                {"id": c["id"], "type": "function",
                 "function": {"name": c["name"], "arguments": c["arguments"]}}
                for c in calls
            ],
        })

        for c in calls:
            name = c["name"]
            try:
                args = json.loads(c["arguments"])  # complete now that the stream ended
                log(f" {name} ({args})")
                fn = function_name_to_function.get(name)
                result = fn(**args) if fn else f"Error: no tool named '{name}'."
            except Exception as e:
                result = f"Error while running {name}: {e}"
            log(f"    returned: {result}")
            messages.append({"role": "tool", "tool_call_id": c["id"], "content": str(result)})

    # fallback only if nothing was streamed (e.g. MAX_STEPS exhausted)
    if not reply:
        reply = "Sorry, I didn't catch that. Could you rephrase?"
        print("Assistant: " + reply)

    del messages[trace_start:]  # drop tool calls/results, keep history clean
    messages.append({"role": "assistant", "content": reply})
    # no print here, the reply was already streamed