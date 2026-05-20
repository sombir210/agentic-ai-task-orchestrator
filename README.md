# Agentic AI Multi-Step Task Orchestrator

## Overview

This project is a multi-agent AI system built using **Python**, **FastAPI**, and **asynchronous programming**. The system takes a complex user query, breaks it into smaller subtasks, processes them through multiple agents, and generates a structured final response.

The project supports **async execution**, **manual batching**, **streaming responses**, and **web search integration**.

## Features

- Multi-agent workflow (Planner, Retriever, Analyzer, Writer)
- Async task execution using `asyncio`
- Manual batching of subtasks
- Real-time streaming response
- Web search integration using DuckDuckGo
- Retry mechanism for failed requests

## Workflow

```text
User Query
    ↓
Planner Agent
    ↓
Retriever Agent
    ↓
Analyzer Agent
    ↓
Writer Agent
    ↓
Final Response


## Tech Stack

* Python
* FastAPI
* Asyncio
* Groq API
* DuckDuckGo Search (DDGS)
* Streamlit

---

## API Endpoint

### POST `/orchestrate`

Example Request:

```json
{
  "query": "Benefits of Python for backend development"
}
```

The system processes the query in multiple steps and returns a final response.

---

## Setup

Install dependencies:

```bash
pip install -r requirements.txt
```

Run FastAPI server:

```bash
uvicorn app.main:app --reload
```

Run Streamlit UI:

```bash
python -m streamlit run streamlit_app.py
```

---

## Challenges Faced

* Managing API rate limits
* Handling async execution efficiently
* Managing multiple subtasks in batches

---

## Future Improvements

* Better response quality
* More specialized agents
* Improved scalability

