# System Architecture — Drone Security Analyst Agent

## 1. Architecture Overview
The prototype combines video-frame extraction, BLIP image captioning, simulated telemetry, context aggregation, SQLite indexing and rule-based security alerts.

## 2. Data Ingestion
The app accepts MP4, MOV and AVI uploads, a built-in sample scenario, and imported BLIP-caption JSON. Simulated telemetry can contain timestamps, coordinates, altitude and location. The prototype does not receive a live drone telemetry stream.

## 3. Video Processing
OpenCV reads uploaded video and extracts frames at a configurable interval. Each frame receives a frame number and a timestamp relative to the video. The Colab inference notebook also samples video frames at a configured interval.

## 4. Visual Analysis
The selected vision model is Hugging Face Transformers model `Salesforce/blip-image-captioning-base`. It generates natural-language image captions from sampled video frames. The model was successfully loaded and tested with CUDA on an NVIDIA T4 GPU in Google Colab. Three generated captions were exported to JSON and imported into the deployed Render dashboard.
The app also contains an optional direct BLIP upload path, but loading the model on the Render Free instance exceeded its 512 MiB memory limit. Therefore, the validated free deployment workflow uses Colab batch inference and JSON import; Render does not host a continuously running BLIP inference endpoint.

## 5. Telemetry
The telemetry module supplies simulated latitude, longitude, altitude and location. Imported BLIP records are marked with unknown telemetry unless the JSON contains telemetry fields. This avoids implying that image captions provide drone coordinates.

## 6. Context Management
The context manager aggregates descriptions, counts person and vehicle-related mentions, counts locations and records first/last timestamps. In the demonstrated sample analysis, it reviewed eight indexed frames, counted three person mentions and four vehicle mentions.

## 7. Frame Indexing and Storage
SQLite stores frame identifiers, timestamps, frame numbers, descriptions, telemetry JSON and alert records. Uniqueness constraints prevent exact duplicate frame and alert records. Search uses SQL text matching against descriptions, telemetry and timestamps; it is not semantic search.

## 8. Security Analyst Logic
The Python rule engine applies deterministic rules:
- A person mentioned near the main gate in at least two late-night frames can trigger a HIGH possible-loitering alert.
- Repeated vehicle-related mentions can trigger a MEDIUM vehicle-activity alert.

The demonstrated sample scenario generated both alert types. LangChain Core RunnableLambda wraps the analysis function when available. The prototype does not call an external chat LLM; alert decisions come from Python rules.

## 9. Dashboard
Streamlit provides video upload, frame interval settings, optional BLIP configuration, sample scenario execution, BLIP JSON import, indexed-frame search and alert review. Pandas displays tabular records.

## 10. Deployment and Continuous Integration
GitHub stores source code and documentation. GitHub Actions runs pytest on pushes and pull requests targeting main. The Python tests workflow completed successfully for commit e49d220. Render hosts the Python 3 Web Service, installs dependencies from requirements.txt and starts Streamlit bound to 0.0.0.0 using Render's $PORT.

Render was selected because the app needs a running Python server. A static-site host cannot execute the Streamlit/Python backend as-is. The Free instance may spin down after inactivity.

## 11. Data Flow
Video is sampled in Colab for BLIP inference. The BLIP captions and frame metadata are exported as JSON and imported through the Render Streamlit interface. SQLite stores the records. The context manager aggregates indexed descriptions, and the rule engine evaluates them to create alerts shown in the dashboard. Separately, the built-in sample scenario supplies simulated descriptions and telemetry for repeatable rule testing.

## 12. Prototype Limitations
- Sample descriptions and telemetry are simulated.
- The validated BLIP workflow uses a temporary Colab GPU runtime and manual JSON import; it is not a persistent inference API.
- Imported BLIP records have unknown telemetry unless telemetry is provided separately.
- Search is keyword-based and does not understand synonyms.
- Alerts are deterministic rule-based outputs, not LLM-generated conclusions.
- SQLite data on Render may not be durable across service replacement or filesystem resets without persistent storage.
- The prototype does not connect to or control a physical drone and is not certified for operational security use.
