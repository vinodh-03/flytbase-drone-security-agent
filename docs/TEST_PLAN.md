# Test Plan — Drone Security Analyst Agent

## Test approach

Validation combines automated unit tests, manual browser testing of the deployed Render application and a separate model-inference test in Google Colab. The sample scenario uses deterministic descriptions and simulated telemetry to test context aggregation and security rules independently of visual inference.

## Test cases and observed results

| ID | Scenario | Expected result | Observed result |
|---|---|---|---|
| TC-01 | Add a frame with timestamp and telemetry | Frame is stored and returned from the index | Passed in database tests and deployed app |
| TC-02 | Search for a caption keyword | Matching frame is returned | Passed: `bike` returned two BLIP records; `bus` returned one |
| TC-03 | Person appears near the main gate in multiple late-night frames | HIGH possible-loitering alert | Passed in sample scenario |
| TC-04 | Vehicle appears in multiple frames | MEDIUM repeated-vehicle alert | Passed in sample scenario |
| TC-05 | Analyze an empty frame list | No alert is generated | Covered by rule behavior; automated test coverage should be expanded |
| TC-06 | Extract frames from a supported video | Timestamped frames are returned | OpenCV frame sampling used in the Colab video workflow |
| TC-07 | Run BLIP on sampled video frames | Natural-language captions are generated | Passed in Colab with Salesforce/blip-image-captioning-base on NVIDIA T4 GPU |
| TC-08 | Import BLIP JSON into Render | Captions and frame metadata appear in SQLite-backed frame index | Passed: three caption records imported and displayed |
| TC-09 | Analyze indexed sample context | Summary and applicable alerts are displayed | Passed: 8 frames reviewed, 3 person mentions, 4 vehicle mentions; HIGH and MEDIUM alerts displayed |

## Automated testing

The GitHub Actions workflow named **Python tests** completed successfully for commit `e49d220` on 2 December 2026. It checked out the repository, configured Python 3.11, installed pytest and LangChain Core, and ran `python -m pytest -q`.

The current repository includes database tests and security/context tests. The browser-based and Colab checks above are manual integration tests, not automated CI tests.

## Model test notes

- Model: `Salesforce/blip-image-captioning-base`.
- Runtime: Google Colab with CUDA available on an NVIDIA T4 GPU.
- Input: sampled frames from a user-provided MP4.
- Three observed captions:
  - 0.00 s: "a man is riding a bike down a steep hill"
  - 2.96 s: "a man riding a bike down a street"
  - 5.92 s: "a bus is parked on the side of a road"
- The Render Free instance previously ran out of memory when loading BLIP. The validated online workflow is therefore Colab batch inference followed by JSON import into Render, not a permanently hosted model endpoint.

## Known limitations

- BLIP captions may omit attributes such as vehicle make, model or colour and may be inaccurate.
- The initial alert rules are keyword-based and should be reviewed against false positives.
- The LangChain Runnable orchestrates deterministic rules; no external conversational LLM is configured.
- Imported captions have unknown telemetry unless telemetry is explicitly included in the JSON.
- SQLite on the Render filesystem is not guaranteed to persist across service replacement or filesystem reset.
