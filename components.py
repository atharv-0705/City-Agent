"""Reusable Streamlit UI components for the City Agent app."""

import html
import json

import streamlit as st

WEATHER_ICON_URL = "https://openweathermap.org/img/wn/{icon}@2x.png"


def try_parse_tool_json(content: str):
    """Return a parsed dict if `content` is one of our tool JSON payloads, else None."""
    if not isinstance(content, str):
        return None
    stripped = content.strip()
    if not stripped.startswith("{"):
        return None
    try:
        data = json.loads(stripped)
    except (json.JSONDecodeError, TypeError):
        return None
    if isinstance(data, dict) and data.get("type") in ("weather", "news"):
        return data
    return None


def render_error_card(message: str):
    st.markdown(
        f'<div class="glass-card error-card">⚠️ {html.escape(message)}</div>',
        unsafe_allow_html=True,
    )


def render_weather_card(data: dict):
    if data.get("error"):
        render_error_card(data["error"])
        return

    icon_url = WEATHER_ICON_URL.format(icon=data.get("icon", "01d"))
    st.markdown(
        f"""
        <div class="glass-card weather-card">
            <img src="{icon_url}" alt="weather icon" />
            <div>
                <div class="w-city">📍 {html.escape(data.get('city', ''))}</div>
                <div class="w-temp">{data.get('temperature_c', '?')}°C</div>
                <div class="w-desc">☁ {html.escape(data.get('description', ''))}</div>
                <div class="w-meta">
                    <span>🌡 Feels like {data.get('feels_like_c', '?')}°C</span>
                    <span>💧 {data.get('humidity_pct', '?')}%</span>
                    <span>🌬 {data.get('wind_speed_ms', '?')} m/s</span>
                </div>
                <div class="w-updated">Last updated: {html.escape(data.get('last_updated', 'n/a'))}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_news_cards(data: dict):
    if data.get("error"):
        render_error_card(data["error"])
        return

    articles = data.get("articles", [])
    if not articles:
        st.markdown(
            f'<div class="glass-card">No recent news found for {html.escape(data.get("city", ""))}.</div>',
            unsafe_allow_html=True,
        )
        return

    for a in articles:
        thumb_html = (
            f'<img class="thumb" src="{a["thumbnail"]}" alt="thumbnail" />'
            if a.get("thumbnail")
            else ""
        )
        date_html = f" · {html.escape(a['published_date'])}" if a.get("published_date") else ""
        st.markdown(
            f"""
            <div class="glass-card news-card">
                {thumb_html}
                <div>
                    <div class="n-title">{html.escape(a.get('title', 'Untitled'))}</div>
                    <div class="n-summary">{html.escape(a.get('summary', ''))}</div>
                    <div class="n-meta">📰 {html.escape(a.get('source', 'Unknown source'))}{date_html}</div>
                    <a class="n-link" href="{a.get('url', '#')}" target="_blank">Read full article →</a>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_tool_result(content: str) -> bool:
    """Render a ToolMessage's content as a card if it's structured JSON.

    Returns True if it rendered a card, False if the caller should fall back
    to showing the raw text.
    """
    data = try_parse_tool_json(content)
    if data is None:
        return False
    if data["type"] == "weather":
        render_weather_card(data)
    elif data["type"] == "news":
        render_news_cards(data)
    return True


def render_tool_status(tool_name: str, status: str):
    """status: 'running' | 'done' | 'error'"""
    icon = {"running": "🔧", "done": "✅", "error": "❌"}.get(status, "🔧")
    label = {
        "running": f"Calling {tool_name}...",
        "done": f"{tool_name} finished",
        "error": f"{tool_name} failed",
    }.get(status, tool_name)
    st.markdown(
        f'<div class="tool-status {status}">{icon} {html.escape(label)}</div>',
        unsafe_allow_html=True,
    )


def render_approval_request(action_requests: list, decided_indices: set) -> dict:
    """Render Approve/Deny buttons for tool calls that are still awaiting a decision.

    `decided_indices` are indices the caller has already resolved (e.g. across
    a previous rerun, when a request has more than one pending tool call) —
    those are skipped. Returns any *new* decisions made during this render
    pass, keyed by index in `action_requests`. The caller merges these into
    persistent state and resumes the agent once every index is decided.
    """
    new_decisions = {}
    for i, req in enumerate(action_requests):
        if i in decided_indices:
            continue
        desc = req.get("description", "")
        st.markdown(
            f"""
            <div class="glass-card approval-card">
                <div class="a-title">🔧 Approval needed: {html.escape(req.get('name', 'tool'))}</div>
                <div class="a-desc">{html.escape(desc)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        col1, col2 = st.columns(2)
        with col1:
            if st.button("✅ Approve", key=f"approve_{i}_{req.get('name')}"):
                new_decisions[i] = {"type": "approve"}
        with col2:
            if st.button("🚫 Deny", key=f"deny_{i}_{req.get('name')}"):
                new_decisions[i] = {"type": "reject", "message": "User denied this action."}
    return new_decisions


def render_sidebar(tools_status: dict, history: list, on_clear):
    with st.sidebar:
        st.markdown("## 🏙️ City Agent")
        st.caption("Ask about the weather or the latest news for any city.")

        st.markdown("### 🧰 Available tools")
        for tool_name, ready in tools_status.items():
            dot_class = "dot-ready" if ready else "dot-idle"
            status_text = "ready" if ready else "no API key set"
            st.markdown(
                f'<div class="sidebar-tool-row"><span class="dot {dot_class}"></span> '
                f'{html.escape(tool_name)} — {status_text}</div>',
                unsafe_allow_html=True,
            )

        st.markdown("### 💬 Conversation history")
        if history:
            for q in history[-8:][::-1]:
                st.caption(f"• {q[:60]}{'...' if len(q) > 60 else ''}")
        else:
            st.caption("No questions yet.")

        st.markdown("---")
        if st.button("🗑️ Clear chat", use_container_width=True):
            on_clear()

        with st.expander("⚙️ Settings"):
            st.caption("Approval is required before every tool call (weather/news).")
            st.caption("Model: Mistral Small, via LangChain's create_agent.")

        with st.expander("ℹ️ About"):
            st.caption(
                "City Agent answers questions about a city's current weather "
                "and recent news, using LangChain + LangGraph with a "
                "human-in-the-loop approval step before every tool call."
            )
