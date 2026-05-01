# Autonomous Research Agent

A LangGraph-powered agent that researches any topic and produces a cited markdown report.

## Architecture

```
Topic → [Planner] → sub-questions → [Researcher] → web search + notes → [Writer] → report.md
```

Three-node graph using `StateGraph`:
- **Planner**: GPT-4o-mini breaks the topic into 4 focused sub-questions.
- **Researcher**: Tavily search per question, then LLM-summarised notes with inline source URLs.
- **Writer**: Compiles notes into a structured markdown report.

## Stack
- LangGraph (state machine for agents)
- LangChain + OpenAI (`gpt-4o-mini`)
- Tavily Search API
- Python 3.10+

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env   # fill in OPENAI_API_KEY and TAVILY_API_KEY
python agent.py "Recent advances in agentic RAG systems"
```

Output: `report.md` in the current directory.

## Web UI

Run the frontend locally with:

```bash
python agent.py serve
```

Then open `http://127.0.0.1:5000` in your browser.

The UI lets you:
- Enter a topic and launch a research run
- View the generated markdown report in the browser
- Copy the report to your clipboard

## Why this design

A linear 3-node graph is the simplest correct shape for "plan → research → write". State accumulates notes and search results via reducers (`Annotated[List, add]`) so the writer node sees everything the researcher gathered. Easy to extend — add a `critic` node that loops back to `researcher` if coverage is weak.

## Possible extensions
- Add a critic/reflection node with conditional edges back to researcher
- Swap Tavily for Brave Search or DuckDuckGo
- Stream tokens with `graph.stream()` for live output
- Persist runs with a `SqliteSaver` checkpointer

## License
MIT
