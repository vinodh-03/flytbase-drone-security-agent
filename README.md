# Drone Security Analyst Agent

## Project Overview
A prototype for reviewing uploaded drone/surveillance video, combining sampled frames with simulated telemetry, maintaining searchable frame history and generating rule-based security alerts. It is not a live drone-control or certified security system.

## Main Features
- Upload MP4, MOV and AVI files (200 MB interface limit).
- Extract frames at configurable intervals with OpenCV.
- Generate image captions with BLIP (Salesforce/blip-image-captioning-base).
- Run BLIP inference in a free Google Colab GPU runtime and export timestamped captions as JSON for import into the deployed dashboard.
- Attach simulated location, latitude, longitude and altitude telemetry.
- Store frames and alerts in SQLite.
- Search records by text in descriptions, telemetry or timestamps.
- Aggregate frame context and generate rule-based security alerts.
- View results in a Streamlit dashboard.
- Avoid inserting identical sample frames and alerts repeatedly.

## Technology Stack — What We Used and Why

| Technology | Use | Why |
|---|---|---|
| Python 3 | Main application language | Strong ecosystem for AI, computer vision and data processing |
| Streamlit | Dashboard and web interface | Builds an interactive Python web app without a separate frontend |
| OpenCV | Video frame extraction | Reads videos and samples frames at selected intervals |
| BLIP (Salesforce/blip-image-captioning-base) | Image captioning | Converts extracted images into text descriptions |
| Hugging Face Transformers | Loads BLIP | Provides the pretrained image-to-text model |
| PyTorch | BLIP model runtime | Executes neural-network operations |
| Google Colab GPU | Free model inference environment | Runs BLIP on a T4 GPU without loading the model into the small Render Free instance |
| Pillow | Image handling | Converts extracted frames into image objects |
| SQLite | Frame and alert storage | Lightweight database without a separate database server |
| Pandas | Dashboard tables | Displays search results and alerts clearly |
| NumPy | Numerical support | Supports image and numerical processing dependencies |
| LangChain Core | Runnable orchestration | Wraps the analysis function in RunnableLambda; no external chat LLM is called |
| pytest | Automated testing | Checks core functions and catches regressions |
| GitHub | Source control | Stores code, documentation and commit history |
| GitHub Actions | Continuous integration | Runs Python tests on pushes and pull requests |
| Render | Cloud hosting | Runs the Streamlit dashboard and backend |

## How the System Works
1. The user uploads a video or loads the built-in sample scenario.
2. OpenCV extracts frames at the selected interval.
3. BLIP generates captions for sampled frames in the Colab inference workflow. Captions and frame metadata are exported as JSON.
4. The user imports the JSON into the Render dashboard through the Import BLIP results tab.
5. Simulated telemetry is attached where real telemetry is not supplied.
6. SQLite stores descriptions, timestamps, frame numbers and telemetry.
7. The search page performs keyword matching on indexed records.
8. The context manager aggregates descriptions, object mentions and location counts.
9. Python security rules evaluate the context and generate alerts.
10. Streamlit displays the summary, indexed frames and alerts.

## Deployment — Why Render?
We selected Render because this project needs a running Python server for Streamlit and its backend logic. A static-site host is designed for prebuilt HTML/CSS/JavaScript and cannot run this Python application as-is.

- GitHub stores and versions the source code.
- Render connects to the GitHub repository, installs dependencies and runs the Streamlit service in the cloud.
- Viewers can access the app through a browser without installing Python locally.
- Automatic deployment can publish new commits from the configured GitHub branch.
- The deployed service is a Render Web Service using Python 3.

Render build command:
```bash
pip install -r requirements.txt
```

Render start command:
```bash
streamlit run app.py --server.port $PORT --server.address 0.0.0.0
```

The project currently uses Render's Free instance. Free services may spin down after inactivity, so the first request after an idle period can be slower.

## Testing and Validation
- Automated Python tests are in the tests/ directory and run with pytest.
- GitHub Actions workflow run for commit `e49d220` completed successfully.
- The deployed Render application was manually checked for BLIP JSON import, frame indexing, keyword search, context aggregation and security alerts.
- Three BLIP captions were generated from sampled frames of a user-provided MP4 in Colab using an NVIDIA T4 GPU and imported into the Render app.
- Search for `bike` returned two matching BLIP-captioned frames; search for `bus` returned one.
- The sample scenario produced a HIGH possible-loitering alert and a MEDIUM repeated-vehicle-activity alert.
- Search is keyword-based: synonyms are not inferred automatically.

## Limitations
- The BLIP model was validated in Google Colab on a T4 GPU. The Render Free instance has a 512 MiB memory limit and previously ran out of memory when loading BLIP directly. Therefore the demonstrated online workflow uses Colab batch inference and JSON import; the deployed Render app does not host a permanently running BLIP model endpoint.
- The sample scenario uses simulated descriptions and telemetry, not a live drone feed.
- Imported BLIP captions are genuine model output, but telemetry for those imported frames is marked unknown unless supplied separately.
- Search is keyword matching, not semantic search.
- Alerts are deterministic Python rules, not conclusions generated by an external LLM.
- LangChain Core is used as a RunnableLambda wrapper; no external chat LLM is called.
- SQLite data is stored on the service filesystem. Without a persistent disk or external database, data may not survive service replacement or filesystem reset.
- The prototype does not connect to or control a physical drone and is not certified for real-world security monitoring.

## Project Structure
```text
app.py                  Streamlit application
src/database.py         SQLite storage and search
src/video_processor.py  OpenCV frame extraction
src/vision.py           BLIP captioning
src/telemetry.py        Simulated telemetry
src/context_manager.py  Context aggregation
src/security_agent.py   Analysis and security rules
tests/                  Automated tests
docs/                   Project documentation
requirements.txt        Python dependencies
.github/workflows/      GitHub Actions workflow
```

## Current Development Stage
**Step 12 — Final validation and documentation.** The Render deployment is live. Automated tests passed in GitHub Actions. BLIP inference was demonstrated in Colab, three generated captions were imported into Render, keyword searches were verified, and the sample context/security rules generated the expected HIGH and MEDIUM alerts. Remaining work is final report preparation, screenshot placement and submission checklist review.
