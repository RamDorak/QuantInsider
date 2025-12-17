#!/bin/bash
# Simple run script for the application

echo "Starting Quant Trading Analytics Application..."
echo "=============================================="
echo ""
echo "This will:"
echo "1. Start the WebSocket data ingestion service"
echo "2. Launch the Streamlit dashboard"
echo ""
echo "Dashboard will be available at: http://localhost:8501"
echo ""
echo "Press Ctrl+C to stop the application"
echo ""

python app.py

