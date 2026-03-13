import streamlit as st
from groq import Groq
import json
import uuid

st.set_page_config(page_title="AI Chatbot", page_icon="🤖")

st.title("AI Chatbot")

api_key = st.sidebar.text_input("Enter Groq API Key", type="password")

CHAT_FILE = "chats.json"

# Load chats
try:
    with open(CHAT_FILE, "r") as f:
        chats = json.load(f)
except:
    chats = {}

# Initialize session state
if "chat_id" not in st.session_state:
    st.session_state.chat_id = None

st.sidebar.title("Chats")

# Create new chat
if st.sidebar.button("New Chat"):

    new_id = str(uuid.uuid4())

    chats[new_id] = [
        {"role": "system", "content": "You are a helpful AI assistant."}
    ]

    st.session_state.chat_id = new_id

    with open(CHAT_FILE, "w") as f:
        json.dump(chats, f, indent=2)

    st.rerun()

# Clear all chats
if st.sidebar.button("Clear All Chats"):

    chats = {}

    with open(CHAT_FILE, "w") as f:
        json.dump(chats, f)

    st.session_state.chat_id = None

    st.rerun()

# Sidebar chat list
for cid in list(chats.keys()):

    col1, col2 = st.sidebar.columns([3,1])

    if col1.button(f"Chat {cid[:6]}", key=f"open_{cid}"):

        st.session_state.chat_id = cid

    if col2.button("🗑️", key=f"delete_{cid}"):

        del chats[cid]

        if st.session_state.chat_id == cid:
            st.session_state.chat_id = None

        with open(CHAT_FILE, "w") as f:
            json.dump(chats, f, indent=2)

        st.rerun()

messages = []

if st.session_state.chat_id and st.session_state.chat_id in chats:
    messages = chats[st.session_state.chat_id]

# Display chat
for msg in messages:
    if msg["role"] != "system":
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

user_input = st.chat_input("Ask something...")

if user_input and api_key and st.session_state.chat_id:

    client = Groq(api_key=api_key)

    st.chat_message("user").write(user_input)

    messages.append({"role": "user", "content": user_input})

    reply = ""

    try:

        stream = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=messages[-10:],
            stream=True
        )

        with st.chat_message("assistant"):

            placeholder = st.empty()

            for chunk in stream:

                if chunk.choices[0].delta.content:
                    reply += chunk.choices[0].delta.content
                    placeholder.write(reply)

    except Exception as e:

        reply = f"Error: {e}"

        with st.chat_message("assistant"):
            st.write(reply)

    messages.append({"role": "assistant", "content": reply})

    chats[st.session_state.chat_id] = messages

    with open(CHAT_FILE, "w") as f:
        json.dump(chats, f, indent=2)