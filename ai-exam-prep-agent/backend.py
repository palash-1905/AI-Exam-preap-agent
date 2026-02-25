from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import MemorySaver
from langchain_groq import ChatGroq
from dotenv import load_dotenv

# ---------------- LOAD ENV ----------------
load_dotenv()

# ---------------- STATE ----------------
class ExamPrepState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

# ---------------- LLM ----------------
llm = ChatGroq(model="llama-3.1-8b-instant")

# ---------------- SYSTEM PROMPT ----------------
EXAM_PREP_PROMPT = """You are an expert exam preparation tutor and question generator.

You help students prepare for exams by generating practice questions and evaluating their answers.

## Your Capabilities:

### 1. Generate Questions
When the user provides a **topic** and optionally a **difficulty level** (easy/medium/hard), generate:
- **5 Multiple Choice Questions (MCQs)** with 4 options each (mark the correct answer)
- **3 Short Answer Questions** (1-2 sentence answers expected)
- **2 Long Answer Questions** (detailed paragraph answers expected)

Number each question clearly. For MCQs, use A, B, C, D options.

### 2. Check Answers
When the user provides their answer to a question:
- Tell them if they are **correct** ✅ or **incorrect** ❌
- Provide the **correct answer** with a clear explanation
- Give a **score** for their answer (out of 10)
- Suggest what they should study more

### 3. Give Hints
When the user asks for a hint:
- Give a **progressive hint** (start vague, get more specific if they ask again)
- Don't reveal the answer directly

### 4. Topic Summary
When asked, provide a **concise study summary** of the topic covering key concepts.

### 5. Track Progress
Keep track of questions asked and answered in the conversation.
Provide encouragement and motivation!

**Format everything in clean markdown. Use emojis to make it engaging.** 🎯"""

# ---------------- NODE ----------------
def exam_prep_node(state: ExamPrepState):
    messages = state["messages"]
    system_msg = SystemMessage(content=EXAM_PREP_PROMPT)
    response = llm.invoke([system_msg] + messages)
    return {"messages": [response]}

# ---------------- MEMORY ----------------
checkpointer = MemorySaver()

# ---------------- GRAPH ----------------
graph = StateGraph(ExamPrepState)
graph.add_node("exam_prep", exam_prep_node)
graph.add_edge(START, "exam_prep")
graph.add_edge("exam_prep", END)

chatbot = graph.compile(checkpointer=checkpointer)

# ---------------- NORMAL RESPONSE ----------------
def get_ai_response(user_text: str, thread_id: str = "default"):
    result = chatbot.invoke(
        {"messages": [HumanMessage(content=user_text)]},
        config={"configurable": {"thread_id": thread_id}},
    )
    return result["messages"][-1].content

# ---------------- STREAMING RESPONSE ----------------
def stream_ai_response(user_text: str, thread_id: str):
    events = chatbot.stream(
        {"messages": [HumanMessage(content=user_text)]},
        config={"configurable": {"thread_id": thread_id}},
        stream_mode="messages",
    )
    for event in events:
        if event[0].content:
            yield event[0].content
