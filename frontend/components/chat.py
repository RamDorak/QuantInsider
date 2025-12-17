"""Chat UI components for Streamlit."""
import streamlit as st
from typing import List, Dict
from backend.utils.timezone import now_ist

def render_chat_message(message: Dict[str, str], is_user: bool = False):
    """Render a single chat message as simple text.
    
    Args:
        message: Dictionary with 'role' and 'content' keys
        is_user: Whether this is a user message
    """
    role = message.get('role', 'user')
    content = message.get('content', '')
    timestamp = message.get('timestamp', now_ist().strftime('%H:%M'))
    
    if role == 'user' or is_user:
        # User message - simple text with label
        st.markdown(f"**You** ({timestamp}):")
        st.write(content)
    else:
        # Bot message - simple text with label
        st.markdown(f"**Assistant** ({timestamp}):")
        st.write(content)
    
    st.markdown("---")

def render_chat_history(messages: List[Dict[str, str]]):
    """Render entire chat history.
    
    Args:
        messages: List of message dictionaries
    """
    if not messages:
        st.info("Start a conversation by asking a question below!")
        return
    
    for message in messages:
        render_chat_message(message, is_user=(message.get('role') == 'user'))

def render_chat_input(key: str = "chat_input") -> str:
    """Render chat input field.
    
    Args:
        key: Unique key for the input widget
        
    Returns:
        User input string (empty if not submitted)
    """
    col1, col2 = st.columns([5, 1])
    
    with col1:
        user_input = st.text_input(
            "Ask a question...",
            key=f"{key}_text",
            placeholder="e.g., What's the current spread between BTC and ETH?",
            label_visibility="collapsed"
        )
    
    with col2:
        send_button = st.button("Send", key=f"{key}_send", use_container_width=True)
    
    if send_button and user_input:
        return user_input.strip()
    
    return ""

