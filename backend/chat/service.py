"""Chat service using Gemini LLM via LangChain."""
import os
from typing import List, Dict, Any, Optional
from backend.config import GEMINI_API_KEY, GEMINI_MODEL, CHAT_HISTORY_LIMIT
from backend.chat.context_builder import ContextBuilder
from backend.chat.prompts import build_prompt
from backend.utils.logger import logger

try:
    from langchain_google_genai import ChatGoogleGenerativeAI
    try:
        from langchain.schema import HumanMessage, AIMessage, SystemMessage
    except ImportError:
        from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
    LANGCHAIN_AVAILABLE = True
    LEGACY_LANGCHAIN = False
except ImportError:
    try:
        from langchain_community.llms import GoogleGenerativeAI
        LANGCHAIN_AVAILABLE = True
        LEGACY_LANGCHAIN = True
    except ImportError:
        try:
            from langchain.llms import GoogleGenerativeAI
            LANGCHAIN_AVAILABLE = True
            LEGACY_LANGCHAIN = True
        except ImportError:
            LANGCHAIN_AVAILABLE = False
            LEGACY_LANGCHAIN = False

class TradingChatbot:
    """Trading recommendation chatbot using Gemini LLM."""
    
    def __init__(self, storage=None):
        """Initialize chatbot.
        
        Args:
            storage: TickStorage instance (optional)
        """
        if not LANGCHAIN_AVAILABLE:
            raise ImportError(
                "LangChain is not installed. Install with: pip install langchain langchain-google-genai"
            )
        
        if not GEMINI_API_KEY:
            raise ValueError(
                "GEMINI_API_KEY not set. Set it in environment variable or .env file."
            )
        
        # Initialize LLM
        try:
            if LEGACY_LANGCHAIN:
                self.llm = GoogleGenerativeAI(
                    model=GEMINI_MODEL,
                    google_api_key=GEMINI_API_KEY,
                    temperature=0.7
                )
            else:
                self.llm = ChatGoogleGenerativeAI(
                    model=GEMINI_MODEL,
                    google_api_key=GEMINI_API_KEY,
                    temperature=0.7
                )
        except Exception as e:
            logger.error(f"Failed to initialize Gemini LLM: {e}")
            raise
        
        self.context_builder = ContextBuilder(storage)
        self.conversation_history: List[Dict[str, str]] = []
    
    def get_response(
        self,
        user_message: str,
        include_context: bool = True,
        refresh_context: bool = False
    ) -> str:
        """Get chatbot response.
        
        Args:
            user_message: User's message/question
            include_context: Whether to include market data context
            refresh_context: Whether to refresh context data
            
        Returns:
            Bot response string
        """
        try:
            # Build context if needed
            context = ""
            if include_context:
                context = self.context_builder.build()
            
            # Build prompt
            prompt = build_prompt(
                user_message=user_message,
                context=context,
                conversation_history=self.conversation_history
            )
            
            # Get LLM response
            if LEGACY_LANGCHAIN:
                response = self.llm(prompt)
            else:
                # Split prompt into system and user parts
                prompt_parts = prompt.split("Question:")
                system_content = prompt_parts[0] if len(prompt_parts) > 0 else ""
                user_content = prompt_parts[1].split("Answer")[0].strip() if len(prompt_parts) > 1 else user_message
                
                messages = [
                    SystemMessage(content=system_content),
                    HumanMessage(content=user_content)
                ]
                response_obj = self.llm.invoke(messages)
                response = response_obj.content if hasattr(response_obj, 'content') else str(response_obj)
            
            # Clean and validate response
            response = str(response).strip()
            if not response:
                response = "I apologize, but I didn't receive a valid response. Please try again."
            
            # Update conversation history
            self.conversation_history.append({"role": "user", "content": user_message})
            self.conversation_history.append({"role": "assistant", "content": response})
            
            # Limit history size
            if len(self.conversation_history) > CHAT_HISTORY_LIMIT * 2:
                self.conversation_history = self.conversation_history[-CHAT_HISTORY_LIMIT * 2:]
            
            return response
            
        except Exception as e:
            logger.error(f"Error getting chatbot response: {e}")
            return f"I apologize, but I encountered an error: {str(e)}. Please try again."
    
    def clear_history(self):
        """Clear conversation history."""
        self.conversation_history = []
        logger.info("Chat history cleared")
    
    def get_history(self) -> List[Dict[str, str]]:
        """Get conversation history.
        
        Returns:
            List of message dictionaries with 'role' and 'content'
        """
        return self.conversation_history.copy()

