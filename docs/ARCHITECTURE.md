# System Architecture — Drone Security Analyst Agent

## 1. Architecture Overview
The prototype combines video-frame extraction, simulated telemetry, optional visual captioning, context aggregation, SQLite indexing and rule-based security alerts.

## 2. Data Ingestion
The app accepts MP4, MOV and AVI uploads, a built-in sample scenario, and simulated telemetry containing timestamps, coordinates, altitude and location. It does not receive a live drone telemetry stream.

## 3. Video Processing
OpenCV reads uploaded video and extracts one frame at a configurable interval. Each frame receives a frame number and a timestamp relative to the video.

## 4. Visual Analysis
When enabled, Hugging Face Transformers loads the pretrained Salesforce/blip-image-captioning-base image-to-text pipeline. BLIP generates a natural-language caption for each extracted frame; Pillow handles image objects. When BLIP is disabled, the app stores a placeholder description. The built-in sample scenario uses predefined descriptions and does not run visual inference.

## 5. Telemetry
The telemetry module supplies simulated latitude, longitude, altitude and location. For uploaded video frames, the current implementation generates sample telemetry; it is not synchronized with a real drone.

## 6. Context Management
The context manager aggregates descriptions, counts person and vehicle-related mentions, counts locations and records first/last timestamps.

## 7. Frame Indexing and Storage
SQLite stores frame identifiers, timestamps, frame numbers, descriptions, telemetry JSON and alert records. Uniqueness constraints prevent exact duplicate frame and alert records. Search uses SQL text matching against descriptions, telemetry and timestamps; it is not semantic search.

## 8. Security Analyst Logic
The Python rule engine applies deterministic rules:
- A person mentioned near the main gate in at least two late-night frames can trigger a HIGH possible-loitering alert.
- Repeated vehicle-related mentions can trigger a MEDIUM vehicle-activity alert.

LangChain Core RunnableLambda wraps the analysis function when available. The prototype does not call an external chat LLM; alert decisions come from Python rules.

## 9. Dashboard
Streamlit provides video upload, frame interval settings, optional BLIP configuration, sample scenario execution, indexed-frame search and alert review. Pandas displays tabular records.

## 10. Deployment and Continuous Integration
GitHub stores source code and documentation. GitHub Actions runs pytest on pushes and pull requests targeting main. Render hosts the Python 3 Web Service, installs dependencies from requirements.txt and starts Streamlit bound to 0.0.0.0 using Render's $PORT.

Render was selected because the app needs a running Python server. A static-site host cannot execute the Streamlit/Python backend as-is. The Free instance may spin down after inactivity.

## 11. Data Flow
Video or sample input enters Streamlit. OpenCV extracts uploaded-video frames. Optional BLIP captions them. Simulated telemetry is attached. SQLite stores the records. The context manager aggregates them, and the rule engine evaluates them to create alerts shown in the dashboard.

## 12. Prototype Limitations
- Sample descriptions and telemetry are simulated.
- BLIP upload analysis needs separate real-video validation and may be memory-intensive on a small hosting instance.
- Search is keyword-based and does not understand synonyms.
- Alerts are deterministic rule-based outputs, not LLM-generated conclusions.
- SQLite data on Render may not be durable across service replacement or filesystem resets without persistent storage.
- The prototype does not connect to or control a physical drone and is not certified for real-world security monitoring.
