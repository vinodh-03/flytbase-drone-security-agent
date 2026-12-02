from datetime import datetime
import json
import tempfile
from pathlib import Path

import pandas as pd
import streamlit as st

from src.context_manager import build_event_context
from src.database import DroneDatabase
from src.security_agent import analyze_context
from src.telemetry import sample_telemetry
from src.video_processor import extract_frames
from src.vision import describe_image, load_caption_model

st.set_page_config(page_title="Drone Security Analyst", page_icon="🛡️", layout="wide")
st.title("🛡️ Drone Security Analyst Agent")
st.caption("Prototype for reviewing drone video, telemetry and security events.")

DB_PATH = Path("data/drone_security.db")
DB_PATH.parent.mkdir(parents=True, exist_ok=True)
db = DroneDatabase(DB_PATH)
db.initialize()

with st.sidebar:
    st.header("Analysis settings")
    frame_interval = st.slider("Seconds between sampled frames", 1, 10, 3)
    use_blip = st.checkbox("Generate descriptions with BLIP (downloads model on first use)", value=False)
    st.caption("For a quick demonstration, use the supplied sample descriptions below. Enable BLIP to analyze uploaded video frames with an image-captioning model.")

tab_video, tab_demo, tab_import, tab_search, tab_alerts = st.tabs(
    ["Video analysis", "Sample scenario", "Import BLIP results", "Search frame index", "Alerts"]
)

with tab_video:
    st.subheader("Analyze a video file")
    video_file = st.file_uploader("Upload MP4, MOV or AVI", type=["mp4", "mov", "avi"])
    if video_file and st.button("Process uploaded video", type="primary"):
        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(video_file.name).suffix) as temp:
            temp.write(video_file.getbuffer())
            video_path = Path(temp.name)
        try:
            frames = extract_frames(video_path, every_seconds=frame_interval)
            if not frames:
                st.warning("No frames could be extracted from this video.")
            else:
                captioner = load_caption_model() if use_blip else None
                progress = st.progress(0)
                for index, frame in enumerate(frames):
                    description = describe_image(frame["image"], captioner) if captioner else "Frame extracted; enable BLIP to generate a visual description."
                    telemetry = sample_telemetry(frame["timestamp"], index)
                    db.add_frame(
                        timestamp=frame["timestamp"],
                        frame_number=frame["frame_number"],
                        description=description,
                        telemetry=telemetry,
                    )
                    progress.progress((index + 1) / len(frames))
                st.success(f"Indexed {len(frames)} frames.")
        except Exception as exc:
            st.error(f"Video processing failed: {exc}")
        finally:
            video_path.unlink(missing_ok=True)

with tab_demo:
    st.subheader("Run a repeatable security scenario")
    st.write("This scenario uses simulated frame descriptions and telemetry to demonstrate indexing, context and alert rules without requiring a video upload or model download.")
    demo_frames = [
        ("2026-12-02 23:56:00", "A person walking near the main gate.", "Main Gate", 18.0),
        ("2026-12-02 23:57:00", "A person standing near the main gate.", "Main Gate", 18.2),
        ("2026-12-02 23:58:00", "A person still standing near the main gate.", "Main Gate", 18.1),
        ("2026-12-02 23:59:00", "A blue pickup truck entering the driveway.", "Driveway", 20.0),
        ("2026-12-03 00:01:00", "The same blue pickup truck passing the garage.", "Garage", 21.0),
    ]
    if st.button("Load sample scenario", type="primary"):
        for number, (timestamp, description, location, altitude) in enumerate(demo_frames, start=1):
            db.add_frame(
                timestamp=timestamp,
                frame_number=number,
                description=description,
                telemetry={"location": location, "altitude_m": altitude, "latitude": 17.72, "longitude": 83.30},
            )
        st.success("Sample frames added to the index.")
    if st.button("Analyze recent indexed frames"):
        rows = db.get_recent_frames(limit=100)
        context = build_event_context(rows)
        result = analyze_context(context)
        for alert in result["alerts"]:
            db.add_alert(alert["severity"], alert["message"], alert["timestamp"])
        st.write(result["summary"])
        if result["alerts"]:
            for alert in result["alerts"]:
                st.warning(f'{alert["severity"]}: {alert["message"]}')
        else:
            st.info("No rule-based alerts were generated for the indexed frames.")


with tab_import:
    st.subheader("Import genuine BLIP captions")
    st.write(
        "Upload the JSON export created by the BLIP Colab notebook. "
        "Each record contains a real model-generated caption and its video timestamp."
    )
    caption_file = st.file_uploader("Upload BLIP results (.json)", type=["json"], key="blip_json")
    if caption_file and st.button("Import BLIP captions", type="primary"):
        try:
            payload = json.load(caption_file)
            records = payload.get("frames", []) if isinstance(payload, dict) else payload
            if not records:
                st.warning("The JSON file contains no frame records.")
            else:
                imported = 0
                model_name = payload.get("model", "Unspecified model") if isinstance(payload, dict) else "Unspecified model"
                for record in records:
                    description = str(record.get("caption", "")).strip()
                    if not description:
                        continue
                    telemetry = record.get("telemetry") or {
                        "location": "Unknown (not provided by imported video)",
                        "altitude_m": None,
                        "latitude": None,
                        "longitude": None,
                    }
                    db.add_frame(
                        timestamp=str(record.get("timestamp", "")),
                        frame_number=int(record.get("frame_number", imported)),
                        description=description,
                        telemetry=telemetry,
                    )
                    imported += 1
                st.success(f"Imported {imported} BLIP-captioned frames.")
                st.caption(f"Caption model recorded in export: {model_name}")
                st.info("These captions can now be searched and included in context analysis. Telemetry remains simulated unless supplied in the export.")
        except (json.JSONDecodeError, TypeError, ValueError, AttributeError) as exc:
            st.error(f"Could not import BLIP results: {exc}")

    if st.button("Analyze imported BLIP frames"):
        rows = db.get_recent_frames(limit=100)
        context = build_event_context(rows)
        result = analyze_context(context)
        for alert in result["alerts"]:
            db.add_alert(alert["severity"], alert["message"], alert["timestamp"])
        st.write(result["summary"])
        for alert in result["alerts"]:
            st.warning(f'{alert["severity"]}: {alert["message"]}')
        if not result["alerts"]:
            st.info("No rule-based alerts were generated for the indexed frames.")

with tab_search:
    st.subheader("Search indexed frames")
    query = st.text_input("Search by object, activity or location", placeholder="e.g. truck, person, main gate")
    if st.button("Search"):
        results = db.search_frames(query, limit=100)
        if results:
            st.dataframe(pd.DataFrame(results), use_container_width=True)
        else:
            st.info("No matching frames found.")

    st.subheader("Latest indexed frames")
    latest = db.get_recent_frames(limit=20)
    if latest:
        st.dataframe(pd.DataFrame(latest), use_container_width=True)
    else:
        st.caption("No frames indexed yet. Upload a video or load the sample scenario.")

with tab_alerts:
    st.subheader("Security alerts")
    alerts = db.get_alerts(limit=50)
    if alerts:
        st.dataframe(pd.DataFrame(alerts), use_container_width=True)
    else:
        st.info("No alerts recorded yet.")

st.divider()
st.caption("Prototype note: uploaded video is analyzed only when BLIP is enabled. The sample scenario uses simulated descriptions and telemetry; it is not a live drone connection.")
