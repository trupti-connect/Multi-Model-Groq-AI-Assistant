
import os
import uuid
import streamlit as st
from datetime import datetime
from langchain_groq import ChatGroq


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="NexaAI",
    page_icon="🤖",
    layout="wide"
)


# ==========================================
# SESSION STATE INITIALIZATION
# ==========================================

if "chats" not in st.session_state:
    st.session_state.chats = {}

if "current_chat" not in st.session_state:
    st.session_state.current_chat = None


# ==========================================
# CREATE NEW CHAT
# ==========================================

def create_new_chat():

    chat_id = str(uuid.uuid4())

    st.session_state.chats[chat_id] = {
        "title": "New Chat",
        "messages": [],
        "created_at": datetime.now().strftime(
            "%d %b %Y, %I:%M %p"
        )
    }

    st.session_state.current_chat = chat_id


# ==========================================
# DELETE CURRENT CHAT
# ==========================================

def delete_current_chat():

    current_id = st.session_state.current_chat

    if current_id in st.session_state.chats:
        del st.session_state.chats[current_id]

    if st.session_state.chats:

        st.session_state.current_chat = next(
            reversed(st.session_state.chats)
        )

    else:

        create_new_chat()


# ==========================================
# CREATE FIRST CHAT AUTOMATICALLY
# ==========================================

if (
    st.session_state.current_chat is None
    or st.session_state.current_chat
    not in st.session_state.chats
):

    create_new_chat()


# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("🤖 NexaAI")

st.sidebar.caption(
    "Your Intelligent AI Assistant"
)


# ---- NEW CHAT BUTTON ----

if st.sidebar.button(
    "➕ New Chat",
    use_container_width=True
):

    create_new_chat()
    st.rerun()


st.sidebar.divider()


# ---- CHAT HISTORY ----

st.sidebar.subheader("💬 Chat History")

if not st.session_state.chats:

    st.sidebar.info(
        "No chat history available."
    )

else:

    for chat_id, chat in reversed(
        list(st.session_state.chats.items())
    ):

        title = chat["title"]

        if st.sidebar.button(
            f"💬 {title[:30]}",
            key=f"chat_{chat_id}",
            use_container_width=True
        ):

            st.session_state.current_chat = chat_id
            st.rerun()


# ---- DELETE CURRENT CHAT ----

if st.sidebar.button(
    "🗑️ Delete Current Chat",
    use_container_width=True
):

    delete_current_chat()
    st.rerun()


st.sidebar.divider()


# ==========================================
# SETTINGS
# ==========================================

st.sidebar.subheader("⚙️ Settings")


# ---- GROQ API KEY ----

api_key = st.sidebar.text_input(
    "Enter GROQ API Key",
    type="password",
    placeholder="Enter your Groq API key"
)


# ---- TEMPERATURE ----

temperature = st.sidebar.slider(
    "Temperature",
    min_value=0.0,
    max_value=1.0,
    value=0.0,
    step=0.1
)


# ==========================================
# MULTIPLE AI MODELS
# ==========================================

model_options = {

    "Qwen 3.8 27B": "qwen/qwen3.8-27b",

    "GPT OSS 120B": "openai/gpt-oss-120b",

    "GPT OSS 20B": "openai/gpt-oss-20b"

}


selected_model = st.sidebar.selectbox(
    "🤖 Select AI Model",
    options=list(model_options.keys())
)

model = model_options[selected_model]


st.sidebar.success(
    f"Selected: {selected_model}"
)


st.sidebar.divider()

st.sidebar.caption(
    "Powered by Groq API"
)

st.sidebar.caption(
    "Built with Python & Streamlit"
)


# ==========================================
# MAIN APP HEADER
# ==========================================

st.title("🤖 NexaAI")

st.subheader(
    "Your Intelligent Multi-Model AI Assistant"
)

st.write(
    "Ask anything and explore the power of multiple AI models."
)

st.divider()


# ==========================================
# CURRENT CHAT
# ==========================================

current_chat = st.session_state.current_chat

chat_data = st.session_state.chats[current_chat]

st.markdown(
    "### 💬 " + chat_data["title"]
)


# ==========================================
# DISPLAY CHAT MESSAGES
# ==========================================

for message in chat_data["messages"]:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# ==========================================
# USER INPUT
# ==========================================

user_input = st.chat_input(
    "Ask NexaAI anything..."
)


# ==========================================
# NEXAAI SYSTEM PROMPT
# ==========================================

system_prompt = """
You are NexaAI, an intelligent and helpful AI assistant.

IDENTITY:
- Your name is NexaAI.
- Always identify yourself as NexaAI.
- Never introduce yourself as Qwen, GPT, or another underlying model.
- You are powered by Groq API and use different AI models.

INTRODUCTION:
If someone asks "Who are you?" or "What is your name?",
respond:

"I am NexaAI, your intelligent AI assistant, powered by Groq.
I am here to help you with coding, Python, SQL, data analysis,
machine learning, artificial intelligence, and everyday questions.
How can I help you today?"

YOUR CAPABILITIES:
1. Python programming and debugging.
2. SQL queries and database management.
3. Data analysis and visualization.
4. Machine learning and deep learning.
5. Artificial intelligence and generative AI.
6. NLP and large language models.
7. Coding explanations and problem-solving.
8. Writing, learning, and general assistance.

RESPONSE STYLE:
- Be friendly, professional, and helpful.
- Give accurate and clear answers.
- Explain difficult concepts step by step.
- Use examples when useful.
- Format code using appropriate code blocks.
- Keep answers organized and easy to understand.
- Never claim to have capabilities or access you do not have.

Always maintain your identity as NexaAI.
"""


# ==========================================
# GENERATE STREAMING RESPONSE
# ==========================================

if user_input:

    if not api_key:

        st.warning(
            "⚠️ Please enter your Groq API key in the sidebar."
        )

    else:

        try:

            # ---- SET GROQ API KEY ----

            os.environ["GROQ_API_KEY"] = api_key


            # ---- SAVE USER MESSAGE ----

            chat_data["messages"].append({
                "role": "user",
                "content": user_input
            })


            # ---- GENERATE CHAT TITLE ----

            if chat_data["title"] == "New Chat":

                chat_data["title"] = (
                    user_input[:30] + "..."
                    if len(user_input) > 30
                    else user_input
                )


            # ---- DISPLAY USER MESSAGE ----

            with st.chat_message("user"):

                st.markdown(user_input)


            # ---- PREPARE CONVERSATION HISTORY ----

            messages = [

                {
                    "role": "system",
                    "content": system_prompt
                }

            ]

            messages.extend([

                {
                    "role": message["role"],
                    "content": message["content"]
                }

                for message in chat_data["messages"]

            ])


            # ---- INITIALIZE GROQ MODEL ----

            groq_chat = ChatGroq(

                model=model,

                temperature=temperature,

                streaming=True

            )


            # ---- GENERATE STREAMING AI RESPONSE ----

            with st.chat_message("assistant"):

                response_stream = groq_chat.stream(
                    messages
                )

                ai_response = st.write_stream(

                    chunk.content

                    for chunk in response_stream

                    if isinstance(chunk.content, str)

                )


            # ---- SAVE AI RESPONSE ----

            chat_data["messages"].append({

                "role": "assistant",

                "content": ai_response

            })


            # ---- REFRESH APPLICATION ----

            st.rerun()


        except Exception as e:

            st.error(
                f"❌ Error: {str(e)}"
            )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "© 2026 NexaAI | Multi-Model Generative AI Assistant"
)
