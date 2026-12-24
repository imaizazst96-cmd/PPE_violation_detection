import logging
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

import streamlit as st

from detector import Detector
from render import render
from video import inspect_video

st.set_page_config(page_title="Construction PPE Video Review")
st.title("Construction PPE Video Review")
st.write("Upload a site video to play it back with on-screen warnings for missing helmets, goggles, gloves and safety shoes.")
st.caption("Checks about once per second, for up to the first two minutes. Each banner shows the latest sample. Review warnings against the footage.")

@st.cache_resource
def detector():
    return Detector()

file = st.file_uploader("Site video · up to 50 MB", type=["mp4", "mov", "avi"])
if file:
    if file.size > 50 * 1024**2:
        st.error("Please upload a clip under 50 MB.")
        st.stop()
    if st.session_state.get("source") != file.file_id:
        st.session_state.pop("movie", None)
        st.session_state.source = file.file_id
    if st.button("Analyze and prepare playback"):
        st.session_state.pop("movie", None)
        status = st.empty()
        try:
            with TemporaryDirectory() as folder:
                directory = Path(folder)
                source = directory / ("input" + Path(file.name).suffix)
                file.seek(0)
                with source.open("wb") as target:
                    shutil.copyfileobj(file, target)
                status.info("Loading PPE model…")
                checks, end = inspect_video(source, detector(), lambda s: status.info(f"Checking video at {s}s…"))
                status.info("Adding timed warnings to the video…")
                st.session_state.movie = render(directory, source, checks, end).read_bytes()
            status.empty()
        except Exception as error:
            logging.exception("Playback preparation failed")
            status.error(f"Could not prepare playback: {error}")
    if "movie" in st.session_state:
        st.video(st.session_state.movie, format="video/mp4")
        st.download_button("Download video with warnings", st.session_state.movie, "ppe_review.mp4", "video/mp4")
