from fastapi import FastAPI, Response
from fastapi.responses import StreamingResponse
import threading
import time

app = FastAPI()

# Global state for camera/audio
stream_state = {"on": False}
stream_lock = threading.Lock()

# Dummy camera/audio logic for demonstration
def camera_stream():
    while True:
        with stream_lock:
            if not stream_state["on"]:
                break
        # Simulate frame (replace with real camera logic)
        time.sleep(0.1)
        yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + b'\xff\xd8\xff\xd9' + b'\r\n')

def audio_stream():
    # Simulate audio (replace with real audio logic)
    while True:
        with stream_lock:
            if not stream_state["on"]:
                break
        time.sleep(0.1)
        yield b'\x00' * 1024

@app.post("/start_stream")
def start_stream():
    with stream_lock:
        stream_state["on"] = True
    return {"status": "stream_started"}

@app.post("/stop_stream")
def stop_stream():
    with stream_lock:
        stream_state["on"] = False
    return {"status": "stream_stopped"}

@app.get("/video_feed")
def video_feed():
    with stream_lock:
        if not stream_state["on"]:
            return Response(content="Stream is not started.", status_code=400)
    return StreamingResponse(camera_stream(), media_type='multipart/x-mixed-replace; boundary=frame')

@app.get("/audio_feed")
def audio_feed():
    with stream_lock:
        if not stream_state["on"]:
            return Response(content="Stream is not started.", status_code=400)
    return StreamingResponse(audio_stream(), media_type='audio/wav')
# Allow running the FastAPI app directly with python api_server.py
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api_server:app", host="127.0.0.1", port=8000, reload=True)

# FastAPI backend for API key authentication and camera streaming

from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse, JSONResponse
import cv2
import threading

app = FastAPI()


# Global flag to control stream state (camera + audio)
stream_on = False
stream_lock = threading.Lock()

def gen_frames():
    """Generator function to yield camera frames as JPEG for MJPEG streaming."""
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        raise RuntimeError("Could not access the camera.")
    while True:
        with stream_lock:
            if not stream_on:
                break
        success, frame = cap.read()
        if not success:
            break
        _, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
    cap.release()


# New endpoints to control both camera and audio streaming
@app.post("/start_stream")
def start_stream():
    global stream_on
    with stream_lock:
        stream_on = True
    return {"status": "stream_started"}

@app.post("/stop_stream")
def stop_stream():
    global stream_on
    with stream_lock:
        stream_on = False
    return {"status": "stream_stopped"}


@app.get("/video_feed")
def video_feed():
    with stream_lock:
        if not stream_on:
            return JSONResponse(content={"error": "Stream is not started."}, status_code=400)
    return StreamingResponse(gen_frames(), media_type='multipart/x-mixed-replace; boundary=frame')

# Assume you already have an /audio_feed endpoint implemented for audio streaming

# Note: Audio streaming is not implemented here. For real-time audio, consider WebRTC or other solutions.
