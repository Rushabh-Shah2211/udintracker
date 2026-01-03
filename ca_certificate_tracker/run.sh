#!/bin/bash
# Startup script for CA Certificate Tracker Application

echo "Starting CA Certificate Tracker Application..."
echo "=============================================="

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "Python3 is not installed. Please install Python3 to run this application."
    exit 1
fi

# Run the application
python3 app.py