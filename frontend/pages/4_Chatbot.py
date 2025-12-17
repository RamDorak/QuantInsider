"""Chatbot page - AI-powered trading recommendations."""
import streamlit as st
from pathlib import Path
import sys
from backend.utils.timezone import now_ist

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv not installed, skip

# Add root directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from frontend.shared_init import initialize_services
from backend.chat.service import TradingChatbot
from backend.utils.logger import logger
from frontend.components.ui_common import render_page_header
from frontend.components.chat import render_chat_history, render_chat_input

# Page configuration
st.set_page_config(
    page_title="Chatbot - Quant Trading Analytics",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize shared services
initialize_services()

# Page content
render_page_header("Trading Assistant Chatbot")

# Disclaimer
st.info(
    "**Disclaimer**: This chatbot provides trading suggestions based on quantitative analysis. "
    "This is not financial advice. Trading involves risk. Always do your own research."
)

# Initialize chatbot in session state
if 'chatbot' not in st.session_state:
    try:
        storage = st.session_state.storage
        st.session_state.chatbot = TradingChatbot(storage=storage)
        st.session_state.chat_messages = []
    except Exception as e:
        st.error(f"Failed to initialize chatbot: {str(e)}")
        st.info("Please ensure GEMINI_API_KEY is set in your environment or .env file.")
        st.stop()

chatbot = st.session_state.chatbot

# Sidebar controls
with st.sidebar:
    st.subheader("Chat Controls")
    
    if st.button("Clear Chat", use_container_width=True):
        chatbot.clear_history()
        st.session_state.chat_messages = []
        st.rerun()
    
    if st.button("Refresh Context", use_container_width=True):
        st.session_state.context_refreshed = True
        st.rerun()
    
    st.markdown("---")
    st.subheader("Example Questions")
    
    example_questions = [
        "What's the current spread between BTC and ETH?",
        "Which pairs have the highest correlation?",
        "Should I enter a mean-reversion trade?",
        "Explain what z-score means",
        "What's a good entry threshold for spread trading?",
        "Recommend a trading strategy based on current data"
    ]
    
    for question in example_questions:
        if st.button(question, key=f"example_{question}", use_container_width=True):
            st.session_state.example_question = question
            st.rerun()

# Handle example question
if 'example_question' in st.session_state:
    user_input = st.session_state.example_question
    del st.session_state.example_question
else:
    user_input = render_chat_input("main_chat")

# Process user input
if user_input:
    # Add user message to history
    user_message = {
        "role": "user",
        "content": user_input,
        "timestamp": now_ist().strftime('%H:%M')
    }
    st.session_state.chat_messages.append(user_message)
    
    # Get bot response
    with st.spinner("Analyzing market data and generating response..."):
        try:
            include_context = True
            refresh_context = st.session_state.get('context_refreshed', False)
            if refresh_context:
                st.session_state.context_refreshed = False
            
            response = chatbot.get_response(
                user_input,
                include_context=include_context,
                refresh_context=refresh_context
            )
            
            # Validate response
            if not response or len(response.strip()) == 0:
                response = "I apologize, but I didn't receive a valid response. Please try again."
            
            bot_message = {
                "role": "assistant",
                "content": response.strip(),
                "timestamp": now_ist().strftime('%H:%M')
            }
            st.session_state.chat_messages.append(bot_message)
            
        except Exception as e:
            logger.error(f"Chatbot error: {e}")
            import traceback
            logger.error(traceback.format_exc())
            error_message = {
                "role": "assistant",
                "content": f"I apologize, but I encountered an error: {str(e)}. Please try again.",
                "timestamp": now_ist().strftime('%H:%M')
            }
            st.session_state.chat_messages.append(error_message)
            st.error(f"Error: {str(e)}")  # Also show error in UI
    
    st.rerun()

# Display chat history
st.subheader("Conversation")
if 'chat_messages' not in st.session_state:
    st.session_state.chat_messages = []

render_chat_history(st.session_state.chat_messages)

# Auto-scroll to bottom (Streamlit will handle this automatically)

