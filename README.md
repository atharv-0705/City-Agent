# City Agent

A web UI for the City Agent, replacing the terminal loop with a dark-themed Streamlit chat interface, weather/news cards, and an
approve/deny button flow for tool calls.

## What this is (and isn't)

This is scoped as an **MVP**, per your own choice: chat interface + weather
and news cards + dark glass theme + approval buttons, working end to end.
**Not included yet:** token-by-token streaming, an expandable tool-log panel
with timings, and persistent history across browser restarts (chat history
currently lives only in the browser session, same as plain `st.session_state`
always does). Say the word and the next pass adds those.

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env
streamlit run app.py
```

## What changed vs. the original `Agents.py`, and why

**1. `Agents.py`'s `while True: input()` loop → `app.py` (Streamlit chat loop).**
The agent logic itself — Mistral LLM, `get_weather`, `get_news`, "approve
every tool call" — is unchanged in spirit. Only the interface around it changed.

**2. Terminal `input()` approval → `HumanInTheLoopMiddleware` + Approve/Deny buttons.**
This was the one part that *couldn't* be a cosmetic wrap. Python's `input()`
blocks a thread waiting on stdin — there's no stdin to wait on in a browser.
LangChain ships a built-in `HumanInTheLoopMiddleware` for exactly this case:
instead of blocking, it *pauses the LangGraph run* (`interrupt()`) and hands
back a structured description of what needs approval. `app.py` renders that
as Approve/Deny buttons, and resumes the same run (`Command(resume=...)`)
once you click one. This requires a `checkpointer` (see `agent.py`) so the
paused state survives Streamlit's rerun-the-whole-script model — without it,
the pause would be lost on the very next interaction.

**3. `get_weather` / `get_news` now return JSON, not pre-formatted strings.**
The original tools returned human-readable sentences. To build a real weather
card (temp, humidity, wind, last-updated) or news cards (thumbnail, source,
summary, link) the UI needs the actual fields, not a sentence to re-parse.
The LLM reads JSON just as well as prose, so this doesn't hurt the agent's
reasoning — the system prompt in `agent.py` tells it not to just repeat the
raw numbers back, since the card already shows them.

**4. New file layout.**
```
City-Agent/
├── app.py            # Streamlit entrypoint: session state, chat loop, approval flow
├── agent.py           # LLM + tools + HITL middleware + checkpointer
├── tools.py            # get_weather, get_news (now return structured JSON)
├── components.py        # chat card renderers: weather, news, approval, error, sidebar
├── styles.py              # dark glass theme CSS
├── requirements.txt
└── .env.example
```
`owntool.py`, `toolcalling.py`, `sequencerrunnable.py`, `parallelrunnable.py`,
`runnablepassthrough.py`, and `newssummarizer.py` from the original repo look
like separate LangChain practice scripts, unrelated to the City Agent flow —
they weren't touched or pulled into this build. Say if that's wrong and any
of them should actually feed into this app.

## Notes on things worth knowing before you demo this

