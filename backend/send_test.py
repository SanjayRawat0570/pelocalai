"""
Simple test script: create a short silent WAV and send it to the backend WebSocket to receive a transcript.

Usage (after backend is running):
    python send_test.py

This will print any messages received from the server.
"""
import io
import wave
import struct
import time
from websocket import create_connection


def make_silence_wav(duration_s=1.0, sample_rate=16000):
    # Generate PCM16 mono silence
    n_samples = int(duration_s * sample_rate)
    buf = io.BytesIO()
    with wave.open(buf, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)  # 16-bit
        wf.setframerate(sample_rate)
        silence = struct.pack('<h', 0)
        wf.writeframes(silence * n_samples)
    return buf.getvalue()


def main():
    ws_url = 'ws://localhost:8000/ws'
    print(f'Connecting to {ws_url}...')
    ws = create_connection(ws_url)
    print('Connected. Sending 1s silent wav...')
    wav_data = make_silence_wav(duration_s=1.0, sample_rate=16000)

    # Send as binary frame
    ws.send_binary(wav_data)

    # Wait for one or more responses (timeout after some seconds)
    ws.settimeout(15)
    try:
        while True:
            msg = ws.recv()
            print('Received:', msg)
    except Exception as e:
        print('Done / timeout / error:', e)
    finally:
        ws.close()


if __name__ == '__main__':
    main()
