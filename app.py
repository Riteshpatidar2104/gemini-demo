import threading
import time
import cv2
from flask import Flask, jsonify
import streamlit as st
import requests

# ================== BACKEND (Flask) ==================
app = Flask(__name__)
camera = None
is_running = False
is_paused = False


@app.route("/start", methods=["POST"])
def start_camera():
    global camera, is_running, is_paused
    if not is_running:
        camera = cv2.VideoCapture(0)
        is_running = True
        is_paused = False
        return jsonify({"status": "started"})
    return jsonify({"status": "already running"})


@app.route("/pause", methods=["POST"])
def pause_camera():
    global is_paused
    if is_running:
        is_paused = True
        return jsonify({"status": "paused"})
    return jsonify({"status": "not running"})


@app.route("/resume", methods=["POST"])
def resume_camera():
    global is_paused
    if is_running and is_paused:
        is_paused = False
        return jsonify({"status": "resumed"})
    return jsonify({"status": "not paused"})


@app.route("/stop", methods=["POST"])
def stop_camera():
    global camera, is_running, is_paused
    if is_running:
        is_running = False
        is_paused = False
        if camera:
            camera.release()
        return jsonify({"status": "stopped"})
    return jsonify({"status": "not running"})


def run_backend():
    app.run(port=5000, debug=False, use_reloader=False)


# Start Flask backend in background
threading.Thread(target=run_backend, daemon=True).start()
time.sleep(1)  # wait for backend to start

# ================== FRONTEND (Streamlit) ==================
st.title("🎥 Camera Control - Single File App")

BACKEND_URL = "http://localhost:5000"

col1, col2, col3, col4 = st.columns(4)

with col1:
    if st.button("Start"):
        res = requests.post(f"{BACKEND_URL}/start")
        try:
            st.success(res.json())
        except:
            st.error(f"Backend error: {res.text}")

with col2:
    if st.button("Pause"):
        res = requests.post(f"{BACKEND_URL}/pause")
        try:
            st.info(res.json())
        except:
            st.error(f"Backend error: {res.text}")

with col3:
    if st.button("Resume"):
        res = requests.post(f"{BACKEND_URL}/resume")
        try:
            st.success(res.json())
        except:
            st.error(f"Backend error: {res.text}")

with col4:
    if st.button("Stop"):
        res = requests.post(f"{BACKEND_URL}/stop")
        try:
            st.warning(res.json())
        except:
            st.error(f"Backend error: {res.text}")


# Show camera frame (if running and not paused)
placeholder = st.empty()
if st.button("Show Camera"):
    cap = cv2.VideoCapture(0)
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        placeholder.image(frame, channels="BGR")
        if not is_running:
            break
    cap.release()




