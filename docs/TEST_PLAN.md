# Test Plan — Drone Security Analyst Agent

## Test approach

The first QA pass uses deterministic sample frame descriptions and simulated telemetry. This validates context aggregation, indexing and alert rules independently of model inference.

## Test cases

| ID | Scenario | Expected result |
|---|---|---|
| TC-01 | Add a frame with a timestamp and telemetry | Frame is stored and returned from the index |
| TC-02 | Search for a vehicle description | Matching frame is returned |
| TC-03 | Person appears near the main gate in multiple late-night frames | HIGH loitering alert is generated |
| TC-04 | Vehicle appears in multiple frames | MEDIUM repeated-vehicle alert is generated |
| TC-05 | Analyze an empty frame list | No alert is generated |
| TC-06 | Extract frames from a supported video | Timestamped frames are returned |

## Validation status

Tests are added to the repository. They must be executed in a Python environment before results are reported. No test pass result is claimed until execution is completed.

## Known limitations

- BLIP captions may omit attributes such as vehicle make, model or colour.
- The initial alert rules are keyword-based and should be reviewed against false positives.
- The LangChain Runnable currently orchestrates deterministic rules; no external conversational LLM is configured.
- SQLite is suitable for a local prototype. Persistent production deployment requires managed storage or a persistent disk.
