#!/bin/bash

# Simple script to run the Python backend

echo "Starting E-commerce Backend API (Python)..."
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Creating one..."
    python3 -m venv venv
    echo ""
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies if needed
if [ ! -f "venv/.installed" ]; then
    echo "Installing dependencies..."
    pip install -r requirements.txt
    touch venv/.installed
    echo ""
fi

# Run seed if database doesn't exist
if [ ! -f "ecommerce.db" ]; then
    echo "Database not found. Running seed..."
    python seed.py
    echo ""
fi

# Start the server
echo "Starting server on port 3000..."
python main.py

