"""
Autonomous Research Agent
-------------------------
A LangGraph-based agent that takes a research topic, plans sub-questions,
searches the web, scrapes pages, and produces a cited research report.
"""

from typing import TypedDict, List, Annotated
from operator import add
from dotenv import load_dotenv

from flask import Flask, jsonify, render_template, request
from langchain_openai import ChatOpenAI
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.graph import StateGraph, END

load_dotenv()


class ResearchState(TypedDict):
    topic: str
    sub_questions: List[str]
    search_results: Annotated[List[dict], add]
    notes: Annotated[List[str], add]
    final_report: str


llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
search_tool = TavilySearchResults(max_results=4)


def planner_node(state: ResearchState) -> dict:
    """Break the topic into 3-5 specific sub-questions."""
    prompt = f"""You are a research planner. Break this topic into 4 specific,
non-overlapping sub-questions that together cover it well.

Topic: {state['topic']}

Return ONLY the questions, one per line, no numbering."""
    resp = llm.invoke([SystemMessage(content=prompt)])
    questions = [q.strip() for q in resp.content.split("\n") if q.strip()]
    return {"sub_questions": questions[:4]}


def researcher_node(state: ResearchState) -> dict:
    """Search the web for each sub-question and take notes."""
    all_results = []
    all_notes = []
    for q in state["sub_questions"]:
        results = search_tool.invoke(q)
        all_results.append({"question": q, "results": results})

        summary_prompt = f"""Question: {q}

Search results:
{results}

Write a concise factual answer with inline source URLs in [brackets]."""
        note = llm.invoke([HumanMessage(content=summary_prompt)]).content
        all_notes.append(f"### {q}\n{note}")
    return {"search_results": all_results, "notes": all_notes}


def writer_node(state: ResearchState) -> dict:
    """Compile notes into a polished markdown report."""
    notes_text = "\n\n".join(state["notes"])
    prompt = f"""Write a professional markdown research report on:
"{state['topic']}"

Use these researched notes (preserve the source URLs):

{notes_text}

Structure: # Title, ## Executive Summary, ## Key Findings (subsections),
## Conclusion, ## Sources."""
    report = llm.invoke([HumanMessage(content=prompt)]).content
    return {"final_report": report}


def build_graph():
    g = StateGraph(ResearchState)
    g.add_node("planner", planner_node)
    g.add_node("researcher", researcher_node)
    g.add_node("writer", writer_node)
    g.set_entry_point("planner")
    g.add_edge("planner", "researcher")
    g.add_edge("researcher", "writer")
    g.add_edge("writer", END)
    return g.compile()


def run_research(topic: str) -> str:
    graph = build_graph()
    result = graph.invoke({"topic": topic})
    return result["final_report"]


app = Flask(__name__)


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/api/research")
def research():
    payload = request.get_json(silent=True) or {}
    topic = (payload.get("topic") or "").strip()

    if not topic:
        return jsonify({"error": "Please enter a research topic."}), 400

    try:
        report = run_research(topic)
        return jsonify({"report": report})
    except Exception as exc:
        return jsonify(
            {
                "error": (
                    "The research run failed. Check your OPENAI_API_KEY and "
                    "TAVILY_API_KEY, then try again."
                ),
                "details": str(exc),
            }
        ), 500


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "serve":
        app.run(debug=True)
    else:
        topic = " ".join(sys.argv[1:]) or "Impact of small language models on edge devices in 2025"
        print(f"Researching: {topic}\n")
        report = run_research(topic)
        with open("report.md", "w", encoding="utf-8") as f:
            f.write(report)
        print(report)
        print("\n\nSaved to report.md")
