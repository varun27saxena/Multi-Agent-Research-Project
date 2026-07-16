# Multi-Agent Research System

An automated research pipeline that chains together multiple agents to search, read, write, and critique a report on any given topic — with a Streamlit UI on top of the terminal pipeline.

## How it works

The pipeline runs in four stages:

1. **Search Agent** — searches the web for recent, reliable information on the topic.
2. **Reader Agent** — picks the most relevant result and scrapes it for deeper content.
3. **Writer Chain** — drafts a report combining the search results and scraped content.
4. **Critic Chain** — reviews the drafted report and returns feedback.

## Project structure

```
.
├── agents.py          # Agent/chain builders: search agent, reader agent, writer chain, critic chain
├── tools.py            # Tools used by the agents
├── pipeline.py          # CLI entry point — runs the full pipeline end-to-end
├── app.py               # Streamlit UI for the pipeline
├── requirements.txt      # Python dependencies
└── .gitignore
```

## Setup

This project uses [`uv`](https://github.com/astral-sh/uv) for dependency and environment management.

```bash
uv venv
source .venv/bin/activate   # macOS/Linux
uv pip install -r requirements.txt
```

(Or with plain `pip`, if you're not using `uv`:)
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Environment variables

Create a `.env` file in the project root with whatever API keys your agents/tools require (LLM provider key, search API key, etc. — see `agents.py` and `tools.py` for the exact variable names expected). This file is gitignored and should never be committed.

## Usage

**Run from the terminal:**
```bash
python pipeline.py
```
You'll be prompted to enter a research topic, and the pipeline will print each stage's output as it runs.

**Run the Streamlit UI:**
```bash
streamlit run app.py
```
Enter a topic in the sidebar and click **Run Pipeline** to see live progress through each stage, with the final report, critic feedback, and raw search/scrape data available in separate tabs. The report can be downloaded as a `.md` file.

## Notes

- Each pipeline run calls out to external services (search, scraping, and an LLM) — expect it to take some time depending on your topic and provider.
- The Streamlit UI calls the same underlying agents/chains as `pipeline.py` directly, so both stay in sync with any changes to `agents.py`.
