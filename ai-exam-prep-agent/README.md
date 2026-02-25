# 📝 AI Exam Prep Agent

An AI-powered exam preparation tutor built with LangGraph, Groq (Llama 3.1), and Streamlit.

## Features
- **Question Generation** — MCQs, short answer, and long answer questions
- **Difficulty Levels** — Easy, medium, and hard questions
- **Answer Checking** — Instant feedback with scores and explanations
- **Progressive Hints** — Get hints without full spoilers
- **Topic Summaries** — Quick study material on any topic
- **Chat Memory** — Contextual follow-ups during a quiz session
- **History Tracking** — All sessions saved to SQLite database

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Add your Groq API key to `.env`:
```
GROQ_API_KEY=your_key_here
```

3. Run the app:
```bash
streamlit run frontend.py
```

## Tech Stack
- **LangGraph** — Agent orchestration with memory
- **Groq (Llama 3.1 8B)** — Fast AI inference
- **Streamlit** — Interactive web UI
- **SQLite** — Quiz history persistence
