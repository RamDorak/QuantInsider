"""Main application entry point."""
import sys
import signal
import threading
import time
import subprocess
from pathlib import Path

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv not installed, skip

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from backend.data.ingestion import DataIngestionService
from backend.utils.logger import logger

# Global ingestion service
ingestion_service = None
streamlit_process = None

def signal_handler(sig, frame):
    """Handle shutdown signals."""
    logger.info("Shutdown signal received")
    if ingestion_service:
        logger.info("Stopping ingestion service...")
        ingestion_service.stop()
    if streamlit_process:
        logger.info("Stopping Streamlit...")
        streamlit_process.terminate()
        try:
            streamlit_process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            streamlit_process.kill()
    sys.exit(0)

def start_ingestion():
    """Start data ingestion service in background."""
    global ingestion_service
    
    logger.info("Starting data ingestion service...")
    ingestion_service = DataIngestionService()
    ingestion_service.start()
    
    # Keep running
    try:
        while ingestion_service.is_running():
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Stopping ingestion service...")
        ingestion_service.stop()

def main():
    """Main entry point."""
    global streamlit_process
    
    # Register signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Start ingestion in background thread
    ingestion_thread = threading.Thread(target=start_ingestion, daemon=True)
    ingestion_thread.start()
    
    # Wait a moment for ingestion to start
    time.sleep(2)
    
    logger.info("Starting Streamlit application...")
    logger.info("Dashboard will be available at http://localhost:8501")
    logger.info("Press Ctrl+C to stop the application")
    
    # Run Streamlit using Popen for better signal handling
    # Use main app.py as entry point (Streamlit will auto-detect pages/ directory)
    streamlit_path = Path(__file__).parent / "frontend" / "app.py"
    try:
        streamlit_process = subprocess.Popen([
            sys.executable, "-m", "streamlit", "run", str(streamlit_path),
            "--server.port=8501",
            "--server.address=localhost",
            "--server.headless=true"
        ])
        
        # Wait for process to finish
        streamlit_process.wait()
    except KeyboardInterrupt:
        logger.info("Shutting down...")
        signal_handler(None, None)
    except Exception as e:
        logger.error(f"Error running Streamlit: {e}")
        signal_handler(None, None)

if __name__ == "__main__":
    main()

