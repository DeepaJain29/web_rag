#!/bin/bash

# Start FastAPI backend in the background
echo "Starting FastAPI Backend on port 8000..."
python -m uvicorn api.main:app --host 0.0.0.0 --port 8000 &

# Start Streamlit frontend in the foreground
echo "Starting Streamlit UI on port 8501..."
python -m streamlit run ui/app.py --server.port 8501 --server.address 0.0.0.0
