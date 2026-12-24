---
title: Construction PPE Video Review
sdk: docker
app_port: 7860
---
# Construction PPE Video Review
Upload an MP4, MOV or AVI, click Analyze and prepare playback, then press Play. Warnings are burned into the video and remain visible in the downloaded MP4. Original audio is retained if present. Checks about once per second for up to 120 seconds. The no_shoes class is a visual footwear alert; it cannot verify a shoe's safety certification. A person detector runs first, followed by PPE checks on each detected person crop. The first run also downloads Ultralytics yolov8n-pose.pt. Unknown items are shown separately. The model's explicit no_helmet, no_goggles, no_glove and no_shoes predictions trigger warnings. An unflagged sample is not a compliance decision.

Hugging Face: create a Docker Space on CPU. Upload all eight extracted files to the repository root and commit. The Dockerfile selects Python 3.11.
Streamlit Community Cloud: upload the extracted files to GitHub. Create a deployment pointing to app.py. Select Python 3.11 in Advanced settings before deploying. An existing Python 3.14 deployment requires redeployment. packages.txt installs FFmpeg and fonts. First analysis downloads the public checkpoint. No API key is used.

app.py handles upload and playback, detector.py runs the model, video.py samples the clip, and render.py overlays messages and encodes H.264. Model: https://huggingface.co/keremberke/yolov8n-protective-equipment-detection

## Private local test on Windows
Install Python 3.11 and FFmpeg (ffmpeg -version must work in PowerShell).
In the extracted project folder run:
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address=127.0.0.1 --browser.gatherUsageStats=false
```
Open the localhost address. Models download the first time; inference and video processing run on this computer. Hosted Streamlit runs on the host and receives uploaded videos. Use a non-private clip to test the hosted deployment.

Pose landmarks approximate visibility. A visible wrist, ankle or face can trigger review; a landmark alone never proves an item missing. Partial views can remain inconclusive.
