#!/bin/bash
# Script to run the Admission Chatbot with the correct virtual environment

# Get the directory where the script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
cd "$SCRIPT_DIR"

# Check if venv exists
if [ -d "venv" ]; then
    echo "✅ Using Virtual Environment..."
    ./venv/bin/python3 app.py
else
    echo "⚠️ Virtual environment not found! Falling back to system python..."
    python3 app.py
fi
