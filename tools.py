"""
Tools used by the City Agent.

Both tools return a JSON *string* (not a plain sentence). This is a deliberate
change from the original Agents.py, where get_weather/get_news returned
pre-formatted text. The agent's LLM can still read JSON perfectly fine, and
the Streamlit UI can now json.loads() a ToolMessage's content to decide
whether to render a weather card, a set of news cards, or an error banner.

If a tool call fails (missing API key, network error, city not found) the
JSON payload will contain an "error" key instead of the normal fields. The UI
checks for that key first.
"""

import os
import json
from datetime import datetime, timezone
from urllib.parse import urlparse

import requests
from langchain.tools import tool


@tool
def get_weather(city: str) -> str:
    """Get the current weather for a city.

    Returns a JSON string with temperature, feels-like temperature, humidity,
    wind speed, a short description, an icon code, and when the reading was
    last updated.
    """
    api_key = os.getenv("OPENWEATHER_API_KEY")
    if not api_key:
        return json.dumps({"type": "weather", "error": "OPENWEATHER_API_KEY is not set."})

    url = "http://api.openweathermap.org/data/2.5/weather"
    params = {"q": f"{city},IN", "appid": api_key, "units": "metric"}

    try:
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
    except requests.RequestException as exc:
        return json.dumps({"type": "weather", "error": f"Could not reach the weather service ({exc})."})

    if str(data.get("cod")) != "200":
        return json.dumps({
            "type": "weather",
            "error": data.get("message", "Could not fetch weather for that city."),
            "city": city,
        })

    payload = {
        "type": "weather",
        "city": data.get("name", city),
        "temperature_c": round(data["main"]["temp"], 1),
        "feels_like_c": round(data["main"]["feels_like"], 1),
        "humidity_pct": data["main"]["humidity"],
        "wind_speed_ms": data["wind"]["speed"],
        "description": data["weather"][0]["description"].title(),
        "icon": data["weather"][0]["icon"],
        "last_updated": datetime.fromtimestamp(
            data.get("dt", 0), tz=timezone.utc
        ).strftime("%d %b %Y, %H:%M UTC"),
    }
    return json.dumps(payload)


_tavily_client = None


def _get_tavily_client():
    global _tavily_client
    if _tavily_client is None:
        from tavily import TavilyClient
        _tavily_client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
    return _tavily_client


@tool
def get_news(city: str) -> str:
    """Get recent news headlines about a city.

    Returns a JSON string with a list of articles, each containing a title,
    short summary, source, URL, and thumbnail image where available.
    """
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        return json.dumps({"type": "news", "error": "TAVILY_API_KEY is not set."})

    try:
        client = _get_tavily_client()
        response = client.search(
            query=f"latest news in {city}",
            search_depth="basic",
            max_results=5,
            include_images=True,
        )
    except Exception as exc:  # noqa: BLE001 - surface any provider error to the UI
        return json.dumps({"type": "news", "error": f"Could not reach the news service ({exc})."})

    results = response.get("results", [])
    images = response.get("images", []) or []

    articles = []
    for i, r in enumerate(results):
        url = r.get("url", "")
        source = urlparse(url).netloc.replace("www.", "") if url else "Unknown source"
        content = r.get("content", "") or ""
        articles.append({
            "title": r.get("title", "Untitled"),
            "url": url,
            "summary": (content[:220] + "...") if len(content) > 220 else content,
            "source": source,
            "published_date": r.get("published_date"),
            "thumbnail": images[i] if i < len(images) else None,
        })

    return json.dumps({"type": "news", "city": city, "articles": articles})
