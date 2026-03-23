import streamlit as st
import requests

st.set_page_config(page_title="Agentic Inventory", page_icon="📦", layout="centered")

# Premium Custom CSS
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600&display=swap');
    html, body, [class*="css"]  {
        font-family: 'Inter', sans-serif;
    }
    /* Sleek gradient background */
    .stApp {
        background: radial-gradient(circle at top left, #1a1a2e, #16213e, #0f3460);
        color: #e9eaec;
    }
    
    /* Glassmorphism for chat messages */
    .stChatMessage {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 12px;
        backdrop-filter: blur(10px);
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    
    /* Vibrant Title */
    h1 {
        background: -webkit-linear-gradient(45deg, #00d2ff, #3a7bd5);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        text-align: center;
        margin-bottom: 0;
    }
    
    .stSidebar {
        background-color: rgba(15, 52, 96, 0.4) !important;
        backdrop-filter: blur(10px);
    }
</style>
""", unsafe_allow_html=True)

st.title("📦 Agentic Inventory Manager")
st.markdown("<p style='text-align: center; font-size: 1.1em; color: #a1a1aa;'>Ask the AI agent to manage or search your inventory.</p>", unsafe_allow_html=True)
st.markdown("<br>", unsafe_allow_html=True)

API_URL_DOCKER = "http://backend:8000/query"
API_URL_LOCAL = "http://localhost:8000/query"

# Configuration Sidebar
with st.sidebar:
    st.header("⚙️ System Status")
    st.info("Agent is powered by LangChain and uses Pydantic schema tools to safely interact with SQLite and FAISS Vector Store.")
    if st.button("🧹 Clear Chat History", use_container_width=True):
        st.session_state.messages = [{"role": "assistant", "content": "Chat history cleared! How can I help?"}]

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Hello! I am your AI Inventory Assistant. How can I help you today?"}
    ]

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("E.g., What is the stock of Laptop?"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Agent is reasoning..."):
            try:
                try:
                    response = requests.post(API_URL_DOCKER, json={"query": prompt, "thread_id": "streamlit_session"}, timeout=20)
                except requests.exceptions.ConnectionError:
                    response = requests.post(API_URL_LOCAL, json={"query": prompt, "thread_id": "streamlit_session"}, timeout=20)
                
                if response.status_code == 200:
                    answer = response.json().get("response", "Error processing response")
                else:
                    answer = f"Error from backend: {response.text}"
            except Exception as e:
                answer = f"Could not connect to the backend API. Ensure it is running. Error: {str(e)}"
            
            st.markdown(answer)
    st.session_state.messages.append({"role": "assistant", "content": answer})
