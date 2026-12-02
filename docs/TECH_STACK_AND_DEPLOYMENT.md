# Technology Stack and Deployment

## Application and AI

| Tool | Purpose | Why selected |
|---|---|---|
| Python 3 | Main programming language | Broad ecosystem for AI, computer vision and data processing |
| Streamlit | Web interface | Builds an interactive Python dashboard without a separate frontend |
| OpenCV | Video decoding and frame extraction | Samples frames from uploaded video |
| BLIP image-captioning model | Optional frame description | Converts image content into natural-language captions |
| Hugging Face Transformers | Loads BLIP | Provides the pretrained image-to-text pipeline |
| PyTorch | Model runtime dependency | Executes neural-network operations |
| Pillow | Image handling | Converts frame arrays into image objects |
| Pandas | Dashboard tables | Displays indexed frames and alerts |
| NumPy | Numerical support | Supports image/numerical processing dependencies |
| LangChain Core | Runnable orchestration | Wraps deterministic analysis in RunnableLambda; no external chat model is called |

## Data and Security

| Tool | Purpose | Why selected |
|---|---|---|
| SQLite | Frame and alert database | Lightweight file-based database for a prototype |
| Python rule engine | Security alert decisions | Transparent, testable rules produce severity-labelled alerts |
| Context manager | Combines frame descriptions and telemetry | Helps identify repeated activity across multiple frames |
| pytest | Automated tests | Validates core behavior and catches regressions |

## Source Control, Automation and Hosting

| Tool | Purpose | Why selected |
|---|---|---|
| GitHub | Source repository | Stores code, documentation and commit history |
| GitHub Actions | Continuous integration | Runs tests automatically on pushes and pull requests |
| Render Web Service | Cloud hosting | Runs the Python/Streamlit server and exposes it through a browser URL |

## Why Render Instead of a Static Website Host?
This project must execute Python backend code and run a Streamlit process. A static-site host serves prebuilt HTML, CSS and JavaScript and cannot run this Python application as-is. Render's Web Service supports a Python runtime and a server start command.

GitHub is the source-code repository. Render connects to the repository, installs dependencies and deploys the application. Automatic deployment can be triggered by commits to the configured branch.

## Render Configuration
- Service type: Web Service
- Runtime: Python 3
- Branch: main
- Build command: pip install -r requirements.txt
- Start command: streamlit run app.py --server.port $PORT --server.address 0.0.0.0
- Plan: Free instance

The app binds to 0.0.0.0 and uses Render's assigned $PORT to receive web requests. Render Free services may spin down after inactivity, making the first subsequent request slower.

## End-to-End Workflow
1. User uploads a video or loads the sample scenario in Streamlit.
2. OpenCV extracts frames at the configured interval.
3. Optional BLIP captioning generates descriptions for uploaded video frames.
4. Simulated telemetry is attached to each frame.
5. SQLite stores frame metadata, descriptions, telemetry and alerts.
6. Search performs keyword-based retrieval.
7. The context manager aggregates activity mentions and locations.
8. Python security rules evaluate the context and create alerts.
9. Streamlit displays search results, summaries and alerts.
10. GitHub Actions runs tests on code changes; Render deploys from GitHub.

## Limitations and Future Work
- Sample descriptions and telemetry are simulated, not a live drone feed.
- BLIP upload analysis still needs real-video validation and may exceed memory on a small free instance.
- Search is exact text matching, not semantic search. Truck matches the sample truck descriptions, but vehicle does not automatically match truck.
- Alerts are deterministic Python rules. LangChain Core is a runnable wrapper; no external LLM reasoning is implemented.
- SQLite is stored on the service filesystem. Durable production data requires a persistent disk or managed database.
- The prototype does not control a physical drone and is not certified for operational security use.
