# AI Engineering Stuffs

My Python exercises from Ed Donner’s AI engineering course. Each project has its own folder. All projects share a Python environment, dependencies, and model settings.

| Project | What you’ll practice | Run with |
| --- | --- | --- |
| [01 · Three-model conversation](01_model_conversation/conversation.ipynb) | System prompts, shared conversation history, and turn-taking | JupyterLab or VS Code |
| [02 · Gradio app](02_gradio/app.py) | Model selection, streaming responses, and brochure generation | Python from the terminal |
| [03 · mySmartium support chatbot](03_customer_support/app.py) | Chat history, per-turn instructions, and streaming with Gradio ChatInterface | Python from the terminal |
| [04 · FlightAI](04_tool_calling/app.py) | Tool calling, multiple tool requests, and SQLite fare updates | Python from the terminal |

## Quick start

Run commands from the repository root, the folder containing `pyproject.toml`. These examples use macOS and zsh. If this is your first run, start with [installation](#1-installation).

Projects 01–03 default to local models. Project 04 uses OpenAI. Start Ollama and [download the models](#3-local-models-with-ollama) before your first request. To use cloud models instead, [configure your API keys](#2-configuration-and-api-keys).

Open the conversation notebook with JupyterLab.

```bash
uv sync --locked
uv run jupyter lab 01_model_conversation/conversation.ipynb
```

To run the Gradio app alongside JupyterLab, open another terminal in the same folder.

```bash
uv run python 02_gradio/app.py
```

## 1. Installation

You’ll need Git, uv, Python 3.12, and a browser. For local models, install Ollama as well. If you prefer working in VS Code or Cursor, install the Python and Jupyter extensions.

On macOS with Homebrew, install uv and check that both commands are available.

```bash
brew install uv
uv --version
git --version
```

Without Homebrew, follow the [uv installation guide](https://docs.astral.sh/uv/getting-started/installation/). If you already cloned the repository, open its root folder and skip the first two commands below.

```bash
git clone https://github.com/farismak/ai-engineering-stuffs.git
cd ai-engineering-stuffs
uv python install 3.12
uv sync --locked
uv run python --version
uv run jupyter lab --version
```

### How uv manages the environment

- `.python-version` selects Python 3.12. uv can install it without changing your system Python.
- `pyproject.toml` lists direct dependencies. `uv.lock` records the resolved versions, including the packages those dependencies need. Commit both files.
- `uv sync --locked` prepares the local `.venv` using the existing lockfile. `uv run` uses that environment without manual activation.
- Run `uv tree` to inspect dependencies. When an exercise needs another package, add it with a command such as `uv add pandas`.

| Package | Purpose |
| --- | --- |
| openai | A Python client for services that support the Chat Completions API |
| python-dotenv | Loads settings from the local `.env` file |
| jupyterlab, ipykernel | Provide the notebook interface and the Python process that runs cells |
| gradio | Builds the local web interface and displays streaming responses |
| requests, beautifulsoup4 | Download HTML and extract text using `bs4` |

## 2. Configuration and API keys

After cloning, copy the template. The `-n` option preserves an existing `.env` file. The second command should print `.env`, confirming that Git ignores it.

```bash
cp -n .env.example .env
git check-ignore .env
```

Open `.env` in your editor. The variable names match the course examples. Fill in only the keys you need.

```dotenv
OPENAI_API_KEY=
ANTHROPIC_API_KEY=
GOOGLE_API_KEY=
```

| Model | Where to get a key | Model setting |
| --- | --- | --- |
| GPT | [OpenAI](https://platform.openai.com/api-keys) | `OPENAI_MODEL` |
| Claude | [Anthropic](https://console.anthropic.com/) | `ANTHROPIC_MODEL` |
| Gemini | [Google AI Studio](https://aistudio.google.com/apikey) | `GOOGLE_MODEL` |
| Ollama | Runs locally without a cloud key | `OLLAMA_MODEL` |

Keep the model settings from [.env.example](.env.example). If your account cannot access a model from the exercises, choose an available model that supports Chat Completions. After editing the file, rerun the notebook cells or restart the app.

All projects call `load_dotenv(override=True)`, so values in `.env` take precedence over existing environment variables. The notebook assigns a client to each speaker. The app lets you choose a model from a dropdown. For Ollama, all three use the local endpoint `http://localhost:11434/v1` and the placeholder key `ollama`.

**Privacy and costs.** Cloud providers receive the prompt, including any conversation history or website text you send. Requests may incur charges. Keep keys out of source code, the template, notebook outputs, and Git. Review notebook outputs before publishing and use **Clear All Outputs** when needed.

## 3. Local models with Ollama

Install [Ollama](https://ollama.com/download), open the app, and check that the server responds.

```bash
ollama list
```

If the server is unavailable, run `ollama serve` in a separate terminal and leave it open. Skip this step if the app is already serving requests.

Download all three models for the local conversation. The Gradio app only needs the model you select. Skip downloads for models already listed by `ollama list`.

```bash
ollama pull phi3
ollama pull llama3.2:1b
ollama pull gemma3:270m
ollama list
ollama run phi3 "Explain Python in one sentence."
```

The first response may take longer while Ollama loads the model into memory. Smaller models may struggle to stay in character or write fluent Bosnian.

## 4. Project 01 · Three-model conversation

Open the notebook using the [quick start](#quick-start) command. In VS Code, open the repository folder and the notebook, then choose **Select Kernel → Python Environments → .venv/bin/python**. Run cells in order with **Shift+Enter** or choose **Run All**.

The second code cell controls the conversation.

```python
mode = "local"
rounds = 1
topic = "Will AI replace software developers?"
```

| Mode | Maya | Noah | Priya | Required keys |
| --- | --- | --- | --- | --- |
| local | Phi3 | Llama 3.2 1B | Gemma 3 270M | None |
| mixed | GPT | Claude | Phi3 | OpenAI, Anthropic |
| cloud | GPT | Claude | Gemini | OpenAI, Anthropic, Google |

The default runs one round locally. If you have OpenAI and Anthropic keys, try `mixed`. To reproduce the three-round cloud exercise, set `mode = "cloud"` and `rounds = 3`. That makes nine cloud API calls.

Maya challenges assumptions, Noah looks for a compromise, and Priya examines the evidence. Each call sends two messages. The system message defines the speaker’s role. The user message includes the history combined with `join()`. After each reply, `append()` updates the shared list, so Priya can already see both earlier replies in the first round.

**Exercise.** Check `len(conversation)` after one round. Expect four entries, one from the moderator and three from the speakers. Rerunning the final cell starts a new conversation. After restarting the kernel, run all cells again.

## 5. Project 02 · Gradio and streaming

Run `uv run python 02_gradio/app.py` and open the address printed in the terminal, usually [localhost:7860](http://127.0.0.1:7860). The app runs locally. Press **Ctrl+C** to stop it.

The interface uses Bosnian labels. Each tab handles a separate task.

1. **Ask a question.** In the first tab, enter “Explain Python’s yield keyword in two sentences.” Choose a model and click the submit button.
2. **Generate a brochure.** In the second tab, enter a company name and the full URL of its public homepage. Choose a model and submit. The prompt asks for a short brochure in Bosnian.
3. **Compare models.** Repeat a request with another model and compare response time and quality.

Each request starts fresh. Each tab has its own `gr.Interface`. Gradio passes the values in `inputs` to `fn` in the same order. The first tab calls `stream_model`. The second calls `stream_brochure`, which prepares the website text and uses `yield from` to forward updates from `stream_model`.

With `stream=True`, the model returns text in chunks. The loop adds each chunk to `result`, and `yield result` refreshes the displayed answer.

### What the scraper reads

In [scraper.py](02_gradio/scraper.py), `fetch_website_contents` returns up to 2,000 characters from the homepage title and body combined. The separate `fetch_website_links` function extracts links for future exercises. The brochure generator only reads the homepage.

Sites that require sign-in, block automated requests, or load content through JavaScript may return little usable text. Use trusted public URLs. Keep the app local because it lacks safeguards for accepting arbitrary URLs from public users.

## 6. Project 03 · mySmartium support chatbot

Run the app from the repository root and open the local URL printed in the terminal.

```bash
uv run python 03_customer_support/app.py
```

The default is Ollama with `OLLAMA_MODEL` (Phi3). To use GPT, set `use_ollama = False` in [app.py](03_customer_support/app.py), configure `OPENAI_API_KEY` and `OPENAI_MODEL` in `.env`, and restart. Cloud requests include the previous messages.

Try these messages in the same chat.

1. “My name is Maya. I use Android.” Look for the Google Play recommendation.
2. “Which phone platform did I mention?” The answer depends on the previous exchange.
3. “How much does it cost?” The assistant should direct you to the store listing without guessing a price.

Gradio passes previous turns as `history` and the new question as `message`. The callback keeps the entire chat history and adds instructions to `relevant_system_message` only when the current message contains a matching keyword. It sends the system message, history, and new question in that order. Each `yield` updates the same reply.

The exercise uses a short description based on the [mySmartium homepage](https://mysmartium.com/). It does not fetch live prices or save a chat database. Clear the chat to start over.

## 7. Project 04 · FlightAI

Set `OPENAI_API_KEY` and `OPENAI_MODEL` in `.env`. Choose a model that supports function calling. Run this command from the repository root and open the local URL printed by Gradio.

```bash
uv run python 04_tool_calling/app.py
```

Follow the numbered comments in [app.py](04_tool_calling/app.py) and [tools.py](04_tool_calling/tools.py). Watch the terminal to see which functions the model requests.

1. Ask “How much are return tickets to London and Paris?” Expect $799 and $899 on a fresh database.
2. Ask “Set the London fare to $950.” The update tool writes to the local SQLite database.
3. Restart the app and ask “What is the current London fare?” The new price should persist.
4. Try adding a city with “Set the Sarajevo fare to $320.”

The app creates `04_tool_calling/prices.db` on startup. The database is ignored by Git. Each model request includes both tool descriptions. Python runs the requested functions, attaches each result to its tool call ID, and sends the updated conversation back to the model. A single question can incur several API calls.

Keep this demo local. Anyone with access to the chat can change the sample fares. The demo has no authentication or confirmation step and does not change real airline prices.

## 8. Troubleshooting

| Symptom | What to check |
| --- | --- |
| `ModuleNotFoundError` | Run `uv sync --locked` from the repository root and select this project’s kernel. |
| `NameError` in the notebook | Run the earlier cells that define the missing variables or functions. |
| Ollama does not respond | Check the server, run `ollama list`, and verify the exact model name and tag. |
| HTTP 401 or 403 | Check the API key and account permissions for the selected provider. |
| HTTP 404 | Verify the cloud model name or download the missing local model. |
| HTTP 429 | Check rate limits, remaining credits, and quota. |
| Port already in use | Open the address Gradio prints or stop the previous process. |

## 9. Adding another exercise

Create a folder such as `05_multimodal/` and add an `app.py` file or a notebook. Load `.env` as shown in the first code cell of Project 01, install any new dependencies with `uv add`, and update the project table at the top of this README.
