import json
import os

import gradio as gr
from dotenv import load_dotenv
from openai import OpenAI, OpenAIError

from media import artist, talker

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


def put_message_in_chatbot(user_message, history):
    # 3. Clear the textbox and add the user message before chat() runs.
    if not user_message.strip():
        raise gr.Error("Enter a message first.")
    return "", history + [{"role": "user", "content": user_message}]


def chat(history, enable_audio, enable_image):
    # 4. History already includes the latest question.
    history = [{"role": h["role"], "content": h["content"]} for h in history]
    messages = [{"role": "system", "content": system_message}] + history
    cities = []

    model_response = client.chat.completions.create(
        model=MODEL, reasoning_effort="none", messages=messages, tools=tools
    )

    # 5. Let the model request one or more fare lookups or updates.
    while model_response.choices[0].finish_reason == "tool_calls":
        assistant_message = model_response.choices[0].message
        tool_results, requested_cities = handle_tool_calls(assistant_message)

        # 8. Keep cities from every round and send the results back to the model.
        cities.extend(requested_cities)
        messages.append(assistant_message)
        messages.extend(tool_results)
        model_response = client.chat.completions.create(
            model=MODEL, reasoning_effort="none", messages=messages, tools=tools
        )

    # 9. Only the final reply goes into the visible conversation.
    reply = model_response.choices[0].message.content
    history.append({"role": "assistant", "content": reply})
    voice = None
    image = None

    # 10. Skip the audio API entirely when the checkbox is off.
    if enable_audio:
        try:
            voice = talker(client, reply)
        except OpenAIError as error:
            gr.Warning(f"Audio unavailable: {type(error).__name__}")

    # 11. Use the first city from a fare lookup, just once per turn.
    if enable_image and cities:
        try:
            image = artist(client, cities[0])
        except OpenAIError as error:
            gr.Warning(f"Image unavailable: {type(error).__name__}")

    # 12. Return the three values in the same order as Gradio's outputs.
    return history, voice, image


def handle_tool_calls(assistant_message):
    tool_results = []
    cities = []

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
            cities.append(city)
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

    return tool_results, cities


if __name__ == "__main__":
    # 1. Create this project's own prices.db.
    setup_database()

    # 2. Build the interface and connect the two callbacks.
    with gr.Blocks(title="FlightAI") as ui:
        gr.Markdown("# FlightAI\nAsk about a return fare, for example: How much is a ticket to Tokyo?")
        with gr.Row():
            chatbot = gr.Chatbot(type="messages", height=400, label="FlightAI")
            image_output = gr.Image(height=400, interactive=False, label="Destination")
        audio_output = gr.Audio(autoplay=True, interactive=False, label="Spoken reply")
        with gr.Row():
            audio_checkbox = gr.Checkbox(label="Enable audio", value=False)
            image_checkbox = gr.Checkbox(label="Generate image on fare lookup", value=False)
        gr.Markdown("Optional audio and image requests may incur extra API charges.")
        textbox = gr.Textbox(label="Message", placeholder="Type your question and press Enter")

        textbox.submit(
            put_message_in_chatbot,
            inputs=[textbox, chatbot],
            outputs=[textbox, chatbot]
        ).success(
            chat,
            inputs=[chatbot, audio_checkbox, image_checkbox],
            outputs=[chatbot, audio_output, image_output]
        )

    ui.launch()
