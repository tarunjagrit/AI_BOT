import json
from openai import OpenAI
import os
from dotenv import load_dotenv
from tools import TOOLS, function_name_to_function
load_dotenv()

client = OpenAI(
    base_url= os.getenv("BASE_URL"),
    api_key= os.getenv("API_KEY")
)
messages = []

messages.append(
    {
        "role": "system",
        "content": "You are a friendly and helpful AI assistant. Respond naturally to greetings and casual conversations.Answer clearly and concisely. Use conversation history to understand follow-up questions. If the user asks for weather and time, retrieve both using the appropriate tools. If the user asks for only weather, do not unnecessarily retrieve the time. If the user replies 'yes' to an offer, understand what they are accepting. Never claim that you provided information unless you actually did.Maintain the user's requested information across follow-up questions. When the user changes the city in a follow-up, preserve the previously requested information types. For example, if the user asks for weather and time in Bhilwara,then asks 'what about Jaipur?', retrieve both weather and time for Jaipur. same for other cities also and dont ask the use user that 'Would you like to know the weather and time for another city?' without them explicity asking for it."
    }
)
while True:
    user_input = input("You: ")
    if(user_input.lower() == "exit" or user_input.lower() == "quit" or user_input.lower() == "bye"):
        break

    messages.append(
        {"role": "user",
         "content": user_input
        }
    )   

   ##CHAINED TOOL CALLING
    while True:

        response = client.chat.completions.create(
        model= os.getenv("Model"),
        messages=messages,
        tools=TOOLS,
        )

        msg= response.choices[0].message
        if not msg.tool_calls:
            break

        messages.append(msg)

        for tool_call in msg.tool_calls:
            func_name= tool_call.function.name
            func_args= json.loads(tool_call.function.arguments)
    
            fn =function_name_to_function[func_name]
            result = fn(**func_args)

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": str(result)
            })
        '''
        response = client.chat.completions.create(
            model= os.getenv("Model"),
            messages=messages,
            tools=TOOLS
        )
        '''
    messages.append(
        {
            "role": "assistant",
            "content": msg.content
        }
    )

    print("Assistant: " + msg.content)