import os

import gradio as gr
from dotenv import load_dotenv
from openai import OpenAI

# 1. Choose a model. Set use_ollama to False to use GPT.
load_dotenv(override=True)
use_ollama = False

if use_ollama:
    client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
    MODEL = os.getenv("OLLAMA_MODEL") or "phi3"
else:
    client = OpenAI()
    MODEL = os.getenv("OPENAI_MODEL")

# 2. Give the assistant a role and an example.
system_message = """
You are a customer support assistant for mySmartium.
mySmartium translates live speech on iPhone and Android and shares live captions.
Reply briefly in the customer's language. Use the conversation for follow-up questions.
If you don't know an answer, suggest the Support section at https://mysmartium.com/.
Never invent features or prices.

Customer: Can my audience read what I say?
Assistant: Yes, you can share live captions with everyone in the room.
"""


# 3. Gradio supplies the current message and the previous conversation.
def chat(message, history):
    history = [{"role": h["role"], "content": h["content"]} for h in history]

    # Add instructions for this turn only.
    relevant_system_message = system_message
    question = message.lower()

    if "android" in question:
        relevant_system_message += "\nFor Android, suggest downloading mySmartium from Google Play."
    if "iphone" in question:
        relevant_system_message += "\nFor iPhone, suggest downloading mySmartium from the App Store."
    if "price" in question or "cost" in question or "cijen" in question or "košta" in question:
        relevant_system_message += "\nPricing is not provided here. Suggest checking the app store listing."

    messages = [{"role": "system", "content": relevant_system_message}] + history + [
        {"role": "user", "content": message}
    ]

    stream = client.chat.completions.create(model=MODEL, messages=messages, stream=True)

    response = ""
    for chunk in stream:
        if chunk.choices:
            response += chunk.choices[0].delta.content or ""
            yield response


# 4. Launch the chat interface.
if __name__ == "__main__":
    gr.ChatInterface(fn=chat, type="messages", title="mySmartium Support").launch()
