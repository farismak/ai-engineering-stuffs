# AI Engineering Stuffs

My Python projects from Ed Donner’s AI engineering course. Each project lives in its own numbered folder. All projects share one Python environment and a local `.env` file.

| Folder | What it does |
| --- | --- |
| [01_model_conversation](01_model_conversation/) | Three AI models discuss a topic using a shared conversation history. |
| [02_gradio](02_gradio/) | A Gradio app streams answers and generates brochures from websites. |
| [03_customer_support](03_customer_support/) | A mySmartium support chatbot answers follow-up questions using chat history. |
| [04_tool_calling](04_tool_calling/) | FlightAI uses Python tools to look up and update sample ticket prices in SQLite. |
| [05_multimodal](05_multimodal/) | FlightAI adds optional spoken replies and a destination image for the first fare lookup. |
| [06_svg_drawing](06_svg_drawing/drawing.ipynb) | Compare SVG drawings and response times from GPT and Claude using the same prompt. |

## Run a project

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and run these commands once from the repository root.

```bash
uv sync --locked
cp -n .env.example .env
```

For cloud models, add the required API keys to `.env`. For local models, start [Ollama](https://ollama.com/download) and download the models you want to use with `ollama pull`.

Run one command from the repository root, then open the URL printed in the terminal.

```bash
uv run jupyter lab 01_model_conversation/conversation.ipynb
uv run python 02_gradio/app.py
uv run python 03_customer_support/app.py
uv run python 04_tool_calling/app.py
uv run python 05_multimodal/app.py
uv run jupyter lab 06_svg_drawing/drawing.ipynb
```

For Projects 01 and 06, select **Run All** in JupyterLab. Press **Ctrl+C** in the terminal to stop the server.
