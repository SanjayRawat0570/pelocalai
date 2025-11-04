import asyncio
import tempfile
import os
import subprocess
import json
from concurrent.futures import ThreadPoolExecutor
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MODEL = None
EXECUTOR = ThreadPoolExecutor(max_workers=2)


def convert_to_wav(input_path: str, output_path: str) -> None:
    # Use ffmpeg to convert any input audio to 16k wav mono (Whisper-friendly)
    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        input_path,
        "-ar",
        "16000",
        "-ac",
        "1",
        output_path,
    ]
    subprocess.check_call(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def transcribe_file(model, wav_path: str) -> dict:
    # Blocking transcription call. Uses whisper model's transcribe API.
    # Returns result dict with text and language info.
    if model is None:
        # If model not loaded (dependency missing), return a mock transcript so frontend can be tested
        # without installing heavy dependencies. Set env var MOCK_TRANSCRIBE=0 to disable this behavior.
        mock = os.environ.get("MOCK_TRANSCRIBE", "1")
        if mock != "0":
            return {"text": "[mock transcript — model not loaded]", "language": None}
        raise RuntimeError("Whisper model is not loaded on the server. Install dependencies and restart the server.")

    result = model.transcribe(wav_path)
    # result contains keys: text, segments, language
    return {"text": result.get("text", ""), "language": result.get("language", None)}


@app.on_event("startup")
async def load_model():
    global MODEL
    try:
        import whisper

        # Choose default model size: small (balance of speed/accuracy); adjust as needed
        print("Loading Whisper model (small). This may take a while on first run...")
        MODEL = whisper.load_model("small")
        print("Model loaded.")
    except Exception as e:
        MODEL = None
        print("Warning: Could not load Whisper model at startup:", str(e))
        print("Ensure 'openai-whisper', 'torch' and 'ffmpeg' are installed. Server will still run but transcription will return an error until resolved.")


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            msg = await websocket.receive()
            # We expect binary audio chunks from the frontend
            if "bytes" in msg:
                data: bytes = msg["bytes"]
                # Save to temp input file
                with tempfile.NamedTemporaryFile(delete=False, suffix=".webm") as in_f:
                    in_f.write(data)
                    in_path = in_f.name

                wav_fd, wav_path = tempfile.mkstemp(suffix=".wav")
                os.close(wav_fd)

                try:
                    # Convert to wav (blocking) and transcribe in a thread pool
                    loop = asyncio.get_running_loop()
                    await loop.run_in_executor(EXECUTOR, convert_to_wav, in_path, wav_path)

                    # Run transcription in executor
                    transcribe_result = await loop.run_in_executor(EXECUTOR, transcribe_file, MODEL, wav_path)

                    payload = {"type": "transcript", "text": transcribe_result.get("text", ""), "language": transcribe_result.get("language")}
                    await websocket.send_text(json.dumps(payload))
                except Exception as e:
                    await websocket.send_text(json.dumps({"type": "error", "error": str(e)}))
                finally:
                    try:
                        os.remove(in_path)
                    except Exception:
                        pass
                    try:
                        os.remove(wav_path)
                    except Exception:
                        pass

            elif "text" in msg:
                # Control messages or pings
                text = msg["text"]
                # echo or handle commands
                try:
                    obj = json.loads(text)
                except Exception:
                    obj = None

                if isinstance(obj, dict) and obj.get("cmd") == "ping":
                    await websocket.send_text(json.dumps({"type": "pong"}))
                else:
                    await websocket.send_text(json.dumps({"type": "info", "msg": "text-received"}))

    except WebSocketDisconnect:
        print("Client disconnected")
