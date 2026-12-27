import json
import os

import gradio as gr
from dotenv import load_dotenv
from openai import OpenAI

from tools import setup_database, tools, get_ticket_price_tool, set_ticket_price_tool

load_dotenv(override=True)
client = OpenAI()
MODEL = os.getenv("OPENAI_MODEL")

system_message = """
You are FlightAI, a local airline training assistant. Reply briefly in the user's language.
Always look up current return fares with get_ticket_price_tool. Never guess a price.
Use set_ticket_price_tool only for an explicit request to change a fare in USD.
If the city or new price is missing, ask for it. Only report success after the tool confirms it.
"""


def chat(user_message, history):
    # 3. Combine the system instructions, earlier turns and the new question.
    history = [{"role": h["role"], "content": h["content"]} for h in history]
    messages = [{"role": "system", "content": system_message}] + history + [
        {"role": "user", "content": user_message}
    ]

    # 4. Send the conversation and both tool descriptions to the model.
    model_response = client.chat.completions.create(model=MODEL, reasoning_effort="none", messages=messages, tools=tools)

    # 5. The model can request several tools in a single reply.
    while model_response.choices[0].finish_reason == "tool_calls":
        assistant_message = model_response.choices[0].message
        tool_results = handle_tool_calls(assistant_message)

        # 8. Keep the request and all its results together.
        messages.append(assistant_message)
        messages.extend(tool_results)

        # 9. Ask again. The model may need another tool before it can answer.
        model_response = client.chat.completions.create(model=MODEL, reasoning_effort="none", messages=messages, tools=tools)

    # 10. Return the final answer to Gradio.
    return model_response.choices[0].message.content


def handle_tool_calls(assistant_message):
    tool_results = []

    for tool_call in assistant_message.tool_calls:
        # 6. Read the requested function name and convert JSON into a dictionary.
        tool_name = tool_call.function.name
        arguments = json.loads(tool_call.function.arguments)
        city = arguments.get("city")
        print(f"Calling {tool_name} with {arguments}", flush=True)

        if not isinstance(city, str) or not city.strip():
            result = "Please provide a destination city."
        elif tool_name == "get_ticket_price_tool":
            result = get_ticket_price_tool(city)
        elif tool_name == "set_ticket_price_tool":
            result = set_ticket_price_tool(city, arguments.get("price"))
        else:
            result = "Unknown tool."

        # 7. Match each result to the request that produced it.
        tool_results.append({
            "role": "tool",
            "content": result,
            "tool_call_id": tool_call.id
        })

    return tool_results


if __name__ == "__main__":
    # 1. Prepare the local database.
    setup_database()

    # 2. Start Gradio. Each user message calls chat() at step 3.
    gr.ChatInterface(fn=chat, type="messages", title="FlightAI · Practice fares (USD)").launch()
