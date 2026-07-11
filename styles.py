"""Dark theme CSS for the City Agent app, injected once via st.markdown()."""

CSS = """
<style>
:root {
    --bg-primary: #0b0f19;
    --bg-secondary: #121826;
    --glass-bg: rgba(255, 255, 255, 0.04);
    --glass-border: rgba(255, 255, 255, 0.09);
    --text-primary: #e8ebf5;
    --text-secondary: #8b93a7;
    --accent-start: #6366f1;
    --accent-end: #22d3ee;
    --success: #34d399;
    --error: #f87171;
    --warning: #fbbf24;
    --radius-lg: 18px;
    --radius-md: 12px;
}

/* App background */
.stApp {
    background: radial-gradient(circle at 15% 0%, #161d30 0%, var(--bg-primary) 45%);
    color: var(--text-primary);
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: var(--bg-secondary);
    border-right: 1px solid var(--glass-border);
}

/* Chat bubbles */
div[data-testid="stChatMessage"] {
    background: var(--glass-bg);
    border: 1px solid var(--glass-border);
    border-radius: var(--radius-lg);
    padding: 0.4rem 0.9rem;
    margin-bottom: 0.6rem;
    backdrop-filter: blur(10px);
    transition: transform 0.15s ease;
}
div[data-testid="stChatMessage"]:hover {
    transform: translateY(-1px);
}

/* Chat input pinned bottom bar */
div[data-testid="stChatInput"] {
    background: var(--bg-secondary);
    border-top: 1px solid var(--glass-border);
}

/* Buttons */
.stButton > button {
    border-radius: var(--radius-md);
    border: 1px solid var(--glass-border);
    background: linear-gradient(135deg, var(--accent-start), var(--accent-end));
    color: white;
    font-weight: 600;
    transition: opacity 0.15s ease, transform 0.15s ease;
}
.stButton > button:hover {
    opacity: 0.88;
    transform: translateY(-1px);
}

/* ---------- Custom card components ---------- */

.glass-card {
    background: var(--glass-bg);
    border: 1px solid var(--glass-border);
    border-radius: var(--radius-lg);
    padding: 16px 18px;
    margin: 6px 0 14px 0;
    backdrop-filter: blur(12px);
    animation: fadeIn 0.25s ease;
}

@keyframes fadeIn {
    from { opacity: 0; transform: translateY(4px); }
    to { opacity: 1; transform: translateY(0); }
}

/* Weather card */
.weather-card {
    display: flex;
    align-items: center;
    gap: 14px;
}
.weather-card img { width: 56px; height: 56px; }
.weather-card .w-city {
    font-size: 1.05rem;
    font-weight: 700;
}
.weather-card .w-temp {
    font-size: 1.9rem;
    font-weight: 700;
    background: linear-gradient(135deg, var(--accent-start), var(--accent-end));
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
}
.weather-card .w-desc { color: var(--text-secondary); text-transform: capitalize; }
.weather-card .w-meta {
    display: flex;
    gap: 16px;
    margin-top: 6px;
    font-size: 0.82rem;
    color: var(--text-secondary);
}
.weather-card .w-updated {
    font-size: 0.72rem;
    color: var(--text-secondary);
    margin-top: 4px;
}

/* News cards */
.news-card {
    display: flex;
    gap: 12px;
    align-items: flex-start;
}
.news-card img.thumb {
    width: 84px;
    height: 84px;
    object-fit: cover;
    border-radius: var(--radius-md);
    flex-shrink: 0;
}
.news-card .n-title { font-weight: 700; font-size: 0.95rem; margin-bottom: 2px; }
.news-card .n-summary { color: var(--text-secondary); font-size: 0.85rem; margin-bottom: 6px; }
.news-card .n-meta { font-size: 0.72rem; color: var(--text-secondary); }
.news-card a.n-link {
    display: inline-block;
    margin-top: 6px;
    font-size: 0.78rem;
    font-weight: 600;
    color: var(--accent-end);
    text-decoration: none;
}
.news-card a.n-link:hover { text-decoration: underline; }

/* Tool status pill */
.tool-status {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: 0.78rem;
    padding: 3px 10px;
    border-radius: 999px;
    border: 1px solid var(--glass-border);
    margin-bottom: 8px;
}
.tool-status.running { color: var(--warning); }
.tool-status.done { color: var(--success); }
.tool-status.error { color: var(--error); }

/* Approval card */
.approval-card {
    border: 1px solid var(--warning);
    background: rgba(251, 191, 36, 0.06);
}
.approval-card .a-title { font-weight: 700; margin-bottom: 4px; }
.approval-card .a-desc {
    font-size: 0.85rem;
    color: var(--text-secondary);
    white-space: pre-wrap;
    margin-bottom: 8px;
}

/* Error banner */
.error-card {
    border: 1px solid var(--error);
    background: rgba(248, 113, 113, 0.07);
    color: var(--error);
    font-size: 0.88rem;
}

/* Sidebar tool status dots */
.sidebar-tool-row {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 0.85rem;
    padding: 4px 0;
    color: var(--text-secondary);
}
.dot { width: 8px; height: 8px; border-radius: 50%; display: inline-block; }
.dot-ready { background: var(--success); }
.dot-idle { background: var(--text-secondary); }
</style>
"""
