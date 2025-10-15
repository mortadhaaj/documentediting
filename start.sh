#!/bin/bash

echo "Starting PDF Expert Application..."
echo ""

# Start backend in background
echo "Starting backend server..."
source py_env/bin/activate
cd backend
python app.py &
BACKEND_PID=$!
cd ..

echo "Backend started (PID: $BACKEND_PID)"
echo "Waiting for backend to initialize..."
sleep 3

# Start frontend
echo "Starting frontend..."
cd frontend
npm start &
FRONTEND_PID=$!
cd ..

echo "Frontend started (PID: $FRONTEND_PID)"
echo ""
echo "=========================================="
echo "PDF Expert is running!"
echo "Backend: http://localhost:8000"
echo "Frontend: http://localhost:3000"
echo "=========================================="
echo ""
echo "Press Ctrl+C to stop all services"

# Wait for user interrupt
trap "kill $BACKEND_PID $FRONTEND_PID; exit" INT
wait
