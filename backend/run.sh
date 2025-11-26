#!/bin/bash

echo "Starting AI Document Generator Backend..."

if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Creating one..."
    python3 -m venv venv
fi

source venv/bin/activate

if [ ! -f ".env" ]; then
    echo "ERROR: .env file not found!"
    echo "Please copy .env.example to .env and add your credentials"
    exit 1
fi

if [ ! -f "database.db" ]; then
    echo "Database not found. Initializing..."
    python database.py
fi

echo "Installing/updating dependencies..."
pip install -q -r requirements.txt

echo "Starting Flask server on http://localhost:5000"
python app.py
