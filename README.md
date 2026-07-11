# City Agent – AI-Powered Weather & News Assistant

[![Python Version](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/)
[![Framework](https://img.shields.io/badge/framework-Streamlit-FF4B4B.svg)](https://streamlit.io/)
[![Orchestration](https://img.shields.io/badge/orchestration-LangChain-1C3C3A.svg)](https://langchain.com/)
[![LLM](https://img.shields.io/badge/LLM-Mistral%20AI-FD5E53.svg)](https://mistral.ai/)

City Agent is an AI-powered conversational web application that allows users to ask natural language questions related to cities. The system intelligently determines whether to fetch real-time weather information, retrieve the latest city news, or answer directly using a Large Language Model (LLM).

The project showcases a modern AI Agent architecture utilizing LangChain, tool calling, human-in-the-loop middleware, and external APIs integrated into an interactive and visually stunning Streamlit interface.

---

## 📖 Table of Contents
- [Features](#-features)
- [System Architecture](#-system-architecture)
- [Technology Stack](#-technology-stack)
- [Folder Structure](#-folder-structure)
- [Getting Started](#-getting-started)
  - [Prerequisites](#prerequisites)
  - [Installation](#installation)
  - [Environment Configuration](#environment-configuration)
  - [Running the Application](#running-the-application)
- [How It Works](#-how-it-works)
  - [Human-in-the-Loop Middleware](#human-in-the-loop-middleware)
- [Future Enhancements](#-future-enhancements)
- [License](#-license)

---

## ✨ Features

### 💬 AI Chat Interface
- **Natural Conversations:** Ask questions naturally (e.g., "Should I pack an umbrella for Tokyo?") and get contextual answers.
- **Session History:** Keeps track of your current session's conversation history with auto-scrolling bubble components.
- **Streaming Response:** Experience token-by-token live streaming response for a real-time conversational experience.

### 🛠 Smart Tool Calling
- **Autonomous Routing:** The agent determines if a tool is required for weather or news.
- **Weather Tool:** Retrieves real-time temperature, humidity, wind speed, and description for any city.
- **News Tool:** Fetches up to 3–5 of the latest headlines, summaries, and source URLs for the specified city.

### 🎨 Premium UI Components (Glassmorphism & Dark Theme)
- **Weather Cards:** Beautiful visual cards showing temperature, humidity, wind, and conditions with distinct iconography.
- **News Cards:** Elegant feed layout showcasing headlines, summaries, and clean clickable links to read full articles.
- **Sidebar Panel:** Displays project information, available tools, system status indicators, and a **🗑️ Clear Chat** option.
- **Tool Status & Logs:** Interactive expandable sections showing the execution logs, inputs, and outputs of the tools in real-time.

---

## 🏗 System Architecture

The workflow below illustrates the interactive routing of the City Agent from input to final response:

```
                 User
                  │
                  ▼
          Streamlit Frontend
                  │
                  ▼
            LangChain Agent
                  │
      ┌───────────┴───────────┐
      ▼                       ▼
Weather Tool            News Tool
      │                       │
      ▼                       ▼
OpenWeather API        Tavily Search API
      │                       │
      └───────────┬───────────┘
                  ▼
             Final Response
```

### Execution Flow:
1. **User Question:** The user types a question in the Streamlit UI.
2. **Agent Analysis:** The LangChain agent processes the query using the Mistral LLM to evaluate if a tool call is needed.
3. **Tool Execution:** If a tool is needed, it calls the **Weather Tool** (OpenWeather API) or **News Tool** (Tavily API) after user approval.
4. **Final Response Generation:** The LLM synthesizes the tool output into a conversational response and streams it back to the user.

---

## 💻 Technology Stack

### Frontend & UI
* **Streamlit:** Interactive web framework.
* **HTML/CSS:** Premium dark glassmorphic styling and layout enhancements.

### Backend & Orchestration
* **Python 3.11+**
* **LangChain & LangGraph:** For agent state, tool bindings, and workflow orchestration.

### External Services & APIs
* **Mistral AI:** High-performance LLM powers the conversational and reasoning agent.
* **OpenWeatherMap API:** Supplies real-time weather and temperature statistics.
* **Tavily Search API:** Provides clean, relevant, and summary-friendly search results for city news.

---

## 📁 Folder Structure

```
City-Agent/
│
├── app.py              # Streamlit entrypoint (session state, chat loop, approval UI)
├── agent.py            # LangChain/LangGraph agent definition, tool binding, and HITL state
├── tools.py            # Structured Weather and News tools returning JSON data
├── components.py       # Modular UI components (cards, sidebar, logs, status)
├── styles.py           # Premium dark-theme glassmorphism CSS declarations
├── requirements.txt    # Python dependencies list
├── .env.example        # Example environment configuration template
└── README.md           # Project documentation
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.11 or higher installed on your system.
- API keys from:
  - [Mistral AI Console](https://console.mistral.ai/)
  - [OpenWeatherMap Portal](https://openweathermap.org/api)
  - [Tavily Search Dashboard](https://tavily.com/)

### Installation

1. Clone the repository to your local machine:
   ```bash
   git clone https://github.com/atharv-0705/City-Agent.git
   cd City-Agent
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   # On Windows (Command Prompt/PowerShell):
   .venv\Scripts\activate
   # On macOS/Linux:
   source .venv/bin/activate
   ```

3. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Environment Configuration

1. Create your local environment file by copying the template:
   ```bash
   copy .env.example .env
   ```

2. Open the `.env` file and replace the placeholder values with your actual API keys:
   ```env
   Mistral_API_KEY=your_mistral_api_key_here
   Tavily_API_KEY=your_tavily_api_key_here
   OpenWeather_API_KEY=your_openweather_api_key_here
   ```

> [!IMPORTANT]
> Never commit your `.env` file to public repositories. The project is pre-configured with a `.gitignore` that keeps your secrets safe.

### Running the Application

Launch the Streamlit server:
```bash
streamlit run app.py
```

The application will start, and a browser window should automatically open at `http://localhost:8501`.

---

## ⚙️ How It Works

### Human-in-the-Loop Middleware
Unlike terminal-based scripts that pause execution with `input()`, web applications require an asynchronous pause-and-resume cycle. 

City Agent implements this using **LangGraph's checkpointing state and interrupt mechanism**:
1. When a tool call is decided by the LLM, the agent triggers an `interrupt()`.
2. The Streamlit UI detects the interrupt state and halts the progress bar, displaying **Approve** and **Deny** buttons to the user.
3. Once the user clicks **Approve**, the application resumes the graph run using its session state checkpointer, executing the tool and delivering the result back to the LLM.

---

## 🔮 Future Enhancements
- **Voice Capabilities:** Support for voice queries and spoken audio responses.
- **Air Quality & Forecasts:** Integration of 5-day weather forecasts and real-time Air Quality Indexes (AQI).
- **Travel Companion:** Restaurant recommendations, hotel suggestions, and travel maps integration.
- **Additional Tools:** Wikipedia lookup, currency converter, and trip planning calculators.
- **Persistent Chat History:** Storing historical conversations across sessions via a lightweight database.
- **Multi-Agent Teams:** Separating concerns into specialized sub-agents coordinating under a manager agent.

---

## 📄 License
This project is open-source and available under the [MIT License](LICENSE).
