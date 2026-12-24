---
title: Construction PPE Review
sdk: docker
app_port: 7860
---
# Construction PPE Review

## Hugging Face Spaces (recommended)
1. Extract the ZIP on your computer. Open https://huggingface.co/new-space and create a fresh Space with Docker SDK, Blank template and CPU hardware.
2. Open Files, choose Add file / Upload files, and upload the contents of the extracted folder directly to the repository root. Use the supplied README.md and Dockerfile in place of the template versions. Commit the files.
3. Follow the Build logs until the Space is running. Open App, upload a short MP4, and click Analyze video. The first analysis downloads the fixed public model revision. No token is required for that model.
4. For a build failure, copy the first failing command and its stderr. For a prediction or model download error, check the container logs.

## Streamlit Community Cloud
1. Create a GitHub repository and upload the same extracted files at its root.
2. At https://share.streamlit.io create an app from the repository. Select the branch containing your files and enter app.py as the main file.
3. In Advanced settings choose Python 3.11 and deploy. Cloud installs requirements.txt and packages.txt. The Dockerfile is for Spaces.
4. Run the same upload test. Torch uses CPU wheels. The hosting environment needs internet access to retrieve the model on first analysis.

## Quick checks
Try a short, playable MP4 (even under one second), footage with clearly visible PPE, and footage with a known missing item. Review timestamps against the original video. An unreadable or empty clip should never generate a clean result.

## Project layout
app.py handles uploads, annotated previews and CSV export. detector.py loads a cached YOLO model and filters its predictions. video.py owns temporary files, sampling and cleanup. Increase capacity only after measuring inference latency and RAM. Inference is serialized within each process; for sustained simultaneous jobs, move processing into a worker queue.

## Interpretation
Threshold 0.40 is a starting value, not a validated operating point. At most 120 timestamps are attempted, beginning at zero. The CSV covers sampled timestamps only. A positive helmet prediction in one area never cancels a no_helmet prediction elsewhere. Detections are local boxes; there is no person tracking. Gloves and eye protection can be hard to see at distance. Validate with manually reviewed site footage before operational use.

Model and labels: https://huggingface.co/keremberke/yolov8n-protective-equipment-detection
