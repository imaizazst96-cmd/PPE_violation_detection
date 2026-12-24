---
title: Construction PPE Video Review
sdk: docker
app_port: 7860
---
# Construction PPE Video Review
Upload an MP4, MOV or AVI, click Analyze and prepare playback, then press Play. Warnings are burned into the video and remain visible in the downloaded MP4. Original audio is retained if present. Checks about once per second for up to 120 seconds. The no_shoes class is a visual footwear alert; it cannot verify a shoe's safety certification. A person detector runs first, followed by PPE checks on each detected person crop. The first run also downloads Ultralytics yolov8n.pt. Unknown items are shown separately. The model's explicit no_helmet, no_goggles, no_glove and no_shoes predictions trigger warnings. An unflagged sample is not a compliance decision.

Hugging Face: create a Docker Space on CPU. Upload all eight extracted files to the repository root and commit. The Dockerfile selects Python 3.11.
Streamlit Community Cloud: upload the extracted files to GitHub. Create a deployment pointing to app.py. Select Python 3.11 in Advanced settings before deploying. An existing Python 3.14 deployment requires redeployment. packages.txt installs FFmpeg and fonts. First analysis downloads the public checkpoint. No API key is used.

app.py handles upload and playback, detector.py runs the model, video.py samples the clip, and render.py overlays messages and encodes H.264. Model: https://huggingface.co/keremberke/yolov8n-protective-equipment-detection
