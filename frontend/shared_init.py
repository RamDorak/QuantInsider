"""Shared initialization for Streamlit pages."""
import streamlit as st
from pathlib import Path
import sys

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv not installed, skip

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.data.ingestion import DataIngestionService
from backend.data.storage import TickStorage
from backend.utils.logger import logger
from frontend.components.ui_common import get_ingestion_status, render_sidebar_stats

def initialize_services():
    """Initialize shared services (ingestion, storage) if not already initialized."""
    # Initialize ingestion service
    if 'ingestion_service' not in st.session_state:
        try:
            logger.info("Initializing data ingestion service...")
            st.session_state.ingestion_service = DataIngestionService()
            st.session_state.ingestion_service.start()
            logger.info("Data ingestion service started")
            
            # Give it a moment to connect
            import time
            time.sleep(1)
        except Exception as e:
            logger.error(f"Failed to start ingestion service: {e}")
            st.error(f"Failed to start data ingestion: {e}")
    
    # Check if ingestion is running and restart if needed
    if 'ingestion_service' in st.session_state:
        ingestion = st.session_state.ingestion_service
        if not ingestion.is_running():
            logger.warning("Ingestion service stopped, attempting to restart...")
            try:
                ingestion.start()
                logger.info("Ingestion service restarted")
            except Exception as e:
                logger.error(f"Failed to restart ingestion service: {e}")
    
    # Initialize storage
    if 'storage' not in st.session_state:
        st.session_state.storage = TickStorage()
    
    # Render sidebar status and stats
    ingestion_running, _ = get_ingestion_status()
    st.sidebar.markdown("---")
    if ingestion_running:
        st.sidebar.success("Data ingestion running")
    else:
        st.sidebar.error("Data ingestion stopped")
    
    render_sidebar_stats(st.session_state.storage)

