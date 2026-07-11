"""
City Agent construction.

This replaces Agents.py's blocking `while True: input()` loop and its
terminal-based `human_approval` middleware (which called Python's built-in
`input()` — impossible to satisfy from a web page).

The agent logic itself (Mistral LLM, get_weather/get_news tools, "approve
every tool call" behaviour) is preserved. What changes is *how* approval is
collected:

- The old version: `wrap_tool_call` + blocking `input()` in the terminal.
- This version: `HumanInTheLoopMiddleware`, which pauses the LangGraph run
  with `interrupt()` instead of blocking a thread. Streamlit calls
  `agent.invoke(...)`; if the graph pauses, the result contains an
  `__interrupt__` key describing what needs approval. The app renders
  Approve/Deny buttons, and resumes the *same* run with
  `agent.invoke(Command(resume=...), config=...)` once the user clicks one.

This only works because `create_agent` is given a `checkpointer`, which
persists the paused run's state between Streamlit reruns (Streamlit reruns
the whole script on every interaction, so the paused state cannot simply
live in a local Python variable).
"""

import os
from dotenv import load_dotenv

load_dotenv()

from langchain_mistralai import ChatMistralAI
from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langgraph.checkpoint.memory import InMemorySaver

from tools import get_weather, get_news

SYSTEM_PROMPT = (
    "You are a helpful city assistant. Use the get_weather and get_news "
    "tools to answer questions about weather and news for cities. Keep your "
    "replies short and conversational — the UI already renders a rich card "
    "for tool results, so do not repeat the raw numbers back to the user; "
    "just add a brief, natural comment."
)

# Every browser tab/session gets its own conversation thread inside this one
# checkpointer, so state never leaks between users of the same server process.
_checkpointer = InMemorySaver()
_agent = None


def get_agent():
    """Build the compiled City Agent graph once per process and reuse it.

    Streamlit reruns this module's importing script on every interaction, so
    without caching this would rebuild the LLM client and graph on every
    keystroke. app.py wraps this in @st.cache_resource for the same reason —
    this module-level cache is a fallback for non-Streamlit use (e.g. tests).
    """
    global _agent
    if _agent is None:
        llm = ChatMistralAI(model="mistral-small-2506")

        hitl_middleware = HumanInTheLoopMiddleware(
            interrupt_on={
                "get_weather": {"allowed_decisions": ["approve", "reject"]},
                "get_news": {"allowed_decisions": ["approve", "reject"]},
            },
            description_prefix="City Agent wants to run a tool",
        )

        _agent = create_agent(
            llm,
            tools=[get_weather, get_news],
            system_prompt=SYSTEM_PROMPT,
            middleware=[hitl_middleware],
            checkpointer=_checkpointer,
        )
    return _agent
