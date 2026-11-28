from deepagents import create_deep_agent
from langchain_openrouter import ChatOpenRouter
from deepagents.backends import FilesystemBackend
from langchain.agents.middleware import TodoListMiddleware
from langchain.tools import tool
from dotenv import load_dotenv
from tavily import TavilyClient
import httpx
import os
from pathlib import Path

load_dotenv()

llm = ChatOpenRouter(model="gpt-4.1-mini")

tavily_client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

@tool
def web_search(query: str) -> str:
    """Search the web. Returns titles, URLs and short snippets."""
    response = tavily_client.search(query=query, max_results=5)
    lines = []
    for item in response["results"]:
        lines.append("TITLE: " + item["title"])
        lines.append("URL: " + item["url"])
        lines.append("SNIPPET: " + item["content"])
        lines.append("---")
    return "\n".join(lines)

@tool
def fetch_page(url: str) -> str:
    """Fetch the raw text of a web page (first 20,000 characters)."""
    response = httpx.get(url, timeout=20, follow_redirects=True)
    return response.text[:20000]


# Subagent 1: framework_researcher
framework_researcher = {
    "name": "framework-researcher",
    "description": "Researches ONE agent framework in depth. Give it the framework name and the criteria.",
    "system_prompt": (
        "You research a single AI agent framework. "
        "Use web_search, then fetch_page on official docs and GitHub only. "
        "Return under 300 words: maturity, observability, human-in-the-loop, licensing, "
        "each with a source URL. Facts only, no opinions."
    ),
    "tools": [web_search, fetch_page],
}

# Subagent 2: reviews the draft report, has no web access
report_reviewer = {
    "name": "report-reviewer",
    "description": "Critically reviews a draft report for gaps, unsupported claims and bias.",
    "system_prompt": (
        "You are a strict reviewer. Read the report file you are given. "
        "List missing criteria, claims without a source URL, and unbalanced comparisons."
    )
}

workspace_dir = Path("workspace").resolve()
(workspace_dir / "notes").mkdir(parents=True, exist_ok=True)

agent = create_deep_agent(
    model=llm,
    tools=[web_search],
    subagents=[framework_researcher, report_reviewer],
    middleware=[TodoListMiddleware()],
    system_prompt=(
        "You are a lead technology analyst.\n"
        "1. Plan the work with write_todos.\n"
        "2. Delegate each framework to framework-researcher, one task per framework.\n"
        "3. Save each result to /notes/<framework>.md.\n"
        "4. Write /report.md with a comparison table and a recommendation.\n"
        "5. Ask report-reviewer to review /report.md, then fix the issues it finds."
    ),
    backend=FilesystemBackend(root_dir=str(workspace_dir), virtual_mode=True),
)

task = (
    "Evaluate LangGraph, CrewAI and Microsoft Agent Framework for an enterprise bank. "
    "Cover maturity, observability, human-in-the-loop, and licensing. "
    "End with a recommendation."
)

# Stream so learners can watch the planning, delegation and file writes
for chunk in agent.stream(
    {"messages": [{"role": "user", "content": task}]},
    stream_mode="updates",
):
    for node_name in chunk:
        update = chunk[node_name]
        if update is None or "messages" not in update:
            continue
        last_message = update["messages"][-1]
        tool_calls = getattr(last_message, "tool_calls", None)
        if tool_calls:
            for call in tool_calls:
                print("TOOL CALL ->", call["name"], call["args"])

print("Done. Open ./workspace/report.md")