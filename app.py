from contextlib import closing
import csv
import io
import logging

import streamlit as st

from detector import Detector
from video import MAX_SAMPLES, samples

st.set_page_config(page_title="Construction PPE Review")
st.title("Construction PPE Review")
st.write("Review sampled video frames for possible missing helmets, goggles and gloves.")


@st.cache_resource
def load_detector():
    return Detector()


with st.form("review"):
    upload = st.file_uploader("Site video (up to 50 MB)", type=["mp4", "mov", "avi"])
    interval = st.selectbox("Sample one frame every (seconds)", [1, 2, 5])
    threshold = st.slider("Detection confidence threshold", 0.1, 0.9, 0.4, 0.05)
    run = st.form_submit_button("Analyze video")

if run:
    if upload is None or upload.size > 50 * 1024**2:
        st.error("Choose a video up to 50 MB.")
        st.stop()
    st.caption(f"Reviewing up to {MAX_SAMPLES} samples from the start. Times are approximate.")
    rows = []
    flagged = analyzed = 0
    try:
        with st.spinner("Loading detector and checking frames…"):
            model = load_detector()
            with closing(samples(upload, interval)) as frames:
                for second, frame in frames:
                    if frame is None:
                        rows.append((second, "Unreadable frame", ""))
                        continue
                    missing, labels, preview = model.inspect(frame, threshold)
                    analyzed += 1
                    if missing:
                        flagged += 1
                        status = "Review possible missing " + ", ".join(missing)
                        if flagged <= 5:
                            st.image(preview, channels="BGR", caption=f"{second}s · {status}")
                    else:
                        status = "No explicit missing-PPE detection"
                    rows.append((second, status, ", ".join(labels)))
    except Exception as error:
        logging.exception("Video review failed")
        st.error(f"Review incomplete. {type(error).__name__}: {error}")
        st.stop()
    if not analyzed:
        st.error("Unable to assess this video. No sampled frames could be analyzed.")
        st.stop()
    st.write(f"{flagged} flagged / {analyzed} analyzed · {len(rows)-analyzed} unreadable samples")
    st.caption("Only explicit missing-PPE predictions trigger flags. Review the footage to "
               "confirm each finding. The app does not track individual workers or certify compliance.")
    report = io.StringIO()
    writer = csv.writer(report)
    writer.writerow(["Approximate second", "Review result", "Detected PPE labels"])
    writer.writerows(rows)
    st.download_button("Download frame report", report.getvalue(), "ppe_review.csv",
                       mime="text/csv", on_click="ignore")
