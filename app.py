"""
City Agent — Streamlit UI (MVP)

Covers: chat interface, dark glass theme, sidebar, weather/news cards,
tool-call approval via Approve/Deny buttons, and basic error handling.

Deferred to the next iteration (by choice, to ship a working MVP first):
token-by-token streaming, an expandable tool-log panel with timings, and
persisted conversation history across browser sessions.
"""

import os
import uuid

import streamlit as st
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langgraph.types import Command

from agent import get_agent
from components import render_error_card, render_sidebar, render_tool_result
from components import render_approval_request
from styles import CSS

st.set_page_config(page_title="City Agent", page_icon="🏙️", layout="centered")
st.markdown(CSS, unsafe_allow_html=True)


@st.cache_resource(show_spinner=False)
def cached_agent():
    return get_agent()


def init_state():
    defaults = {
        "thread_id": str(uuid.uuid4()),
        "display_messages": [],       # what gets rendered: user / assistant / tool entries
        "pending_interrupt": None,    # HITLRequest dict while awaiting approval
        "partial_decisions": {},      # index -> decision, accumulated across reruns
        "question_history": [],
        "_raw_message_count": 0,      # how many graph messages we've already displayed
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def clear_chat():
    st.session_state.thread_id = str(uuid.uuid4())
    st.session_state.display_messages = []
    st.session_state.pending_interrupt = None
    st.session_state.partial_decisions = {}
    st.session_state.question_history = []
    st.session_state._raw_message_count = 0


init_state()

tools_status = {
    "get_weather (OpenWeather)": bool(os.getenv("OPENWEATHER_API_KEY")),
    "get_news (Tavily)": bool(os.getenv("TAVILY_API_KEY")),
}
render_sidebar(tools_status, st.session_state.question_history, clear_chat)

st.title("🏙️ City Agent")
st.caption("Ask about the weather or the latest news for a city. Every tool call needs your approval first.")

if not os.getenv("MISTRAL_API_KEY"):
    render_error_card("MISTRAL_API_KEY is not set — the agent can't reach the LLM until it is.")
    st.stop()


def graph_config():
    return {"configurable": {"thread_id": st.session_state.thread_id}}


def process_result(result: dict):
    """Handle a graph.invoke()/resume result: either it paused or it finished."""
    interrupts = result.get("__interrupt__")
    if interrupts:
        st.session_state.pending_interrupt = interrupts[0].value
        return

    st.session_state.pending_interrupt = None
    st.session_state.partial_decisions = {}

    messages = result.get("messages", [])
    already_shown = st.session_state._raw_message_count
    new_messages = messages[already_shown:]
    st.session_state._raw_message_count = len(messages)

    for msg in new_messages:
        if isinstance(msg, ToolMessage):
            st.session_state.display_messages.append(
                {"role": "tool", "content": msg.content, "name": msg.name, "status": msg.status}
            )
        elif isinstance(msg, AIMessage) and msg.content:
            st.session_state.display_messages.append({"role": "assistant", "content": msg.content})


def invoke_agent(user_text: str):
    graph = cached_agent()
    try:
        with st.spinner("City Agent is thinking..."):
            result = graph.invoke({"messages": [HumanMessage(content=user_text)]}, config=graph_config())
        process_result(result)
    except Exception as exc:  # noqa: BLE001 - never let the app hard-crash
        st.session_state.pending_interrupt = None
        st.session_state.display_messages.append({"role": "error", "content": str(exc)})


def resume_agent(decisions_list: list):
    graph = cached_agent()
    try:
        with st.spinner("Resuming..."):
            result = graph.invoke(Command(resume={"decisions": decisions_list}), config=graph_config())
        process_result(result)
    except Exception as exc:  # noqa: BLE001
        st.session_state.pending_interrupt = None
        st.session_state.display_messages.append({"role": "error", "content": str(exc)})


# ---------------------------------------------------------------------------
# Render chat history
# ---------------------------------------------------------------------------
for msg in st.session_state.display_messages:
    if msg["role"] == "user":
        with st.chat_message("user"):
            st.write(msg["content"])
    elif msg["role"] == "assistant":
        with st.chat_message("assistant"):
            st.write(msg["content"])
    elif msg["role"] == "tool":
        with st.chat_message("assistant"):
            rendered = render_tool_result(msg["content"])
            if not rendered:
                icon = "🚫" if msg.get("status") == "error" else "ℹ️"
                st.caption(f"{icon} {msg['content']}")
    elif msg["role"] == "error":
        with st.chat_message("assistant"):
            render_error_card(f"Something went wrong talking to the agent: {msg['content']}")

# ---------------------------------------------------------------------------
# Pending approval, or the chat input
# ---------------------------------------------------------------------------
if st.session_state.pending_interrupt:
    action_requests = st.session_state.pending_interrupt["action_requests"]
    with st.chat_message("assistant"):
        new_decisions = render_approval_request(
            action_requests, set(st.session_state.partial_decisions.keys())
        )
    if new_decisions:
        st.session_state.partial_decisions.update(new_decisions)
        st.rerun()

    if len(st.session_state.partial_decisions) == len(action_requests):
        ordered = [st.session_state.partial_decisions[i] for i in range(len(action_requests))]
        resume_agent(ordered)
        st.rerun()
else:
    prompt = st.chat_input("Ask about the weather or news in a city...")
    if prompt:
        st.session_state.display_messages.append({"role": "user", "content": prompt})
        st.session_state.question_history.append(prompt)
        invoke_agent(prompt)
        st.rerun()
