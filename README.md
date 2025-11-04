# Speech to Text — Local Whisper Web App

This project is a minimal full-stack demo that captures microphone audio in the browser, streams audio blobs to a local backend via WebSocket, and transcribes speech in (potentially mixed) languages using a self-hosted Whisper model.

Features
- Real-time microphone capture in browser
- WebSocket binary streaming to backend
- Local transcription using OpenAI Whisper (or compatible local Whisper forks)
- Live display of transcripts on the frontend

Important notes
- This uses an open-source speech-to-text model that you must deploy locally (the code uses the `openai-whisper` Python package by default). Whisper requires Python, torch, and ffmpeg. Model download can be large.
- For lower-resource CPU inference consider `whisper.cpp` or `faster-whisper`. The server code is structured so you can swap the transcription function.

Quick start (development, local machine)

1. Backend prerequisites

- Python 3.8+
- ffmpeg installed and on PATH

2. Backend setup

```powershell
cd c:\Users\ftt\Desktop\pelocal\backend
python -m venv .venv; .\\.venv\\Scripts\\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
# Choose a model size when first running (the server will download the model if needed)
uvicorn main:app --host 0.0.0.0 --port 8000
```

3. Frontend setup

```powershell
cd c:\Users\ftt\Desktop\pelocal\frontend
npm install
npm run dev
```

Open the frontend URL (typically http://localhost:5173) and click Start Recording.

Notes and next steps
- If you want real-time low-latency streaming with frame-level decoding, consider integrating `whisper.cpp` or `faster-whisper` and incremental decoding.
- For deployment in resource-constrained environments use smaller models (e.g., `small`, `tiny`) or use GPU acceleration.

Files created
- `backend/main.py` — FastAPI WebSocket server and transcription worker
- `backend/requirements.txt` — Python dependencies
- `backend/Dockerfile` — optional dockerfile to run backend
- `frontend/` — Vite + React frontend that streams audio to backend

License: MIT (demo)
