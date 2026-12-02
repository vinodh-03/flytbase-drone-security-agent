# System Architecture — Drone Security Analyst Agent

## 1. Architecture Overview

The system follows a modular pipeline that combines simulated drone telemetry, video-frame processing, visual analysis, context management, event indexing and security alert generation.

## 2. Data Ingestion

The prototype accepts:
- Simulated drone telemetry containing timestamps, position and altitude.
- Video input containing property surveillance footage.

## 3. Video Processing

OpenCV extracts frames from the input video at configurable intervals. Each frame receives a timestamp and a unique identifier.

## 4. Visual Analysis

A Vision-Language Model (BLIP) generates natural-language descriptions of extracted frames.

The descriptions are used to identify relevant objects and activities for subsequent processing.

## 5. Context Management

The context manager combines frame descriptions with telemetry and previously detected events. This helps the agent interpret activities across multiple frames instead of treating every frame independently.

## 6. Frame Indexing and Storage

SQLite stores:
- Frame identifiers.
- Timestamps.
- Frame descriptions.
- Detected objects.
- Associated telemetry.
- Security events and alerts.

The indexed records can be queried by timestamp or object.

## 7. Security Analyst Agent

LangChain will coordinate the context-aware analysis workflow. The agent will use stored event context and predefined security rules to identify potentially suspicious activities.

## 8. Alert Generation

The alert engine evaluates events against configurable rules.

Example:
A person detected near the main gate during late-night hours can trigger a security alert.

## 9. Dashboard

Streamlit provides an interface to:
- View analyzed frames.
- Review detected objects.
- Search historical events.
- Monitor security alerts.

## 10. Data Flow

Telemetry and video input are ingested independently. Video frames are extracted and analyzed by the VLM. Their descriptions are combined with telemetry and event history. The resulting context is indexed in SQLite and passed to the security agent. The alert engine evaluates relevant events and displays results through the dashboard.

## 11. Prototype Limitations

The initial prototype uses simulated telemetry and a supplied video file. It does not connect to a physical drone or provide certified real-world security monitoring.
