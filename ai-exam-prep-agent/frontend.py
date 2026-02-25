from database import save_message, load_messages, get_all_messages
import streamlit as st
import time
import uuid
from backend import stream_ai_response

st.set_page_config(page_title="AI Exam Prep", layout="wide", page_icon="📝")
st.title("📝 AI Exam Prep Agent")
st.caption("Enter a topic — get practice questions, check your answers & track your progress")

# ================= SIDEBAR =================
with st.sidebar:
    st.header("📚 Study Sessions")

    if "chats" not in st.session_state:
        st.session_state.chats = {}

    if "current_chat" not in st.session_state:
        new_id = str(uuid.uuid4())
        st.session_state.current_chat = new_id
        st.session_state.chats[new_id] = []

    if st.button("➕ New Session", use_container_width=True):
        new_id = str(uuid.uuid4())
        st.session_state.current_chat = new_id
        st.session_state.chats[new_id] = []
        st.rerun()

    st.divider()

    for chat_id in st.session_state.chats.keys():
        label = f"📚 {chat_id[:8]}"
        if st.button(label, key=chat_id, use_container_width=True):
            st.session_state.current_chat = chat_id
            st.rerun()

    st.divider()
    st.markdown("### 🎯 How to Use")
    st.markdown("""
    **Step 1:** Enter a topic  
    *"Generate questions on Machine Learning"*
    
    **Step 2:** Answer questions  
    *"My answer to Q1 is B"*
    
    **Step 3:** Get feedback  
    AI checks your answer & explains
    
    **Step 4:** Ask for hints  
    *"Give me a hint for Q3"*
    """)
    
    st.divider()
    st.markdown("### 📋 Quick Prompts")
    st.markdown("""
    - *"Generate hard questions on DBMS"*
    - *"Quiz me on Python OOP"*
    - *"Give me a summary of Networking"*
    - *"Check my answer: Q2 is TCP"*
    - *"Give me a hint for question 5"*
    """)

# ================= CURRENT CHAT =================
current_chat_id = st.session_state.current_chat
if current_chat_id not in st.session_state.chats:
    st.session_state.chats[current_chat_id] = []

messages = st.session_state.chats[current_chat_id]

if not messages:
    db_messages = load_messages(current_chat_id)
    for role, content in db_messages:
        messages.append({"role": role, "content": content})

for msg in messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ================= INPUT =================
user_input = st.chat_input("Enter a topic or answer a question...")

if user_input:
    messages.append({"role": "user", "content": user_input})
    save_message(current_chat_id, "user", user_input)

    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""

        for token in stream_ai_response(user_input, current_chat_id):
            full_response += token
            message_placeholder.markdown(full_response + "▌")
            time.sleep(0.01)

        message_placeholder.markdown(full_response)

    messages.append({"role": "assistant", "content": full_response})
    save_message(current_chat_id, "assistant", full_response)

st.divider()
st.subheader("📊 Quiz History")

if st.button("Show All Sessions"):
    data = get_all_messages()
    import pandas as pd
    df = pd.DataFrame(data, columns=["ID", "Thread ID", "Role", "Message", "Timestamp"])
    st.dataframe(df, use_container_width=True)
