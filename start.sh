#!/bin/bash

echo "======================================"
echo "AI Document Generator - Quick Start"
echo "======================================"
echo ""

if [ ! -f "backend/.env" ]; then
    echo "ERROR: Backend .env file not found!"
    echo ""
    echo "Please follow these steps:"
    echo "1. cd backend"
    echo "2. cp .env.example .env"
    echo "3. Edit .env and add your GEMINI_API_KEY and SECRET_KEY"
    echo ""
    echo "Get Gemini API key from: https://makersuite.google.com/app/apikey"
    exit 1
fi

echo "Starting backend server..."
cd backend
chmod +x run.sh
./run.sh &
BACKEND_PID=$!

sleep 3

echo ""
echo "Starting frontend server..."
cd ../frontend
chmod +x run.sh
./run.sh &
FRONTEND_PID=$!

echo ""
echo "======================================"
echo "Servers started successfully!"
echo "======================================"
echo "Backend:  http://localhost:5000"
echo "Frontend: http://localhost:8000/templates/login.html"
echo ""
echo "Press Ctrl+C to stop both servers"
echo "======================================"

trap "kill $BACKEND_PID $FRONTEND_PID; exit" SIGINT SIGTERM

wait
