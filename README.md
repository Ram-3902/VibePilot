# VibePilot — The Generative AI Volun-tech Co-pilot

VibePilot is a comprehensive full-stack mobile-first intelligence platform built for stadium volunteers at the FIFA World Cup 2026. The application is designed to solve real-world operations issues: crowd management, multilingual translation, and accessibility routing. 

Using an **Explainable AI (XAI) engine**, VibePilot processes crowd telemetry to generate human-readable reasoning and actionable stadium diversion recommendations, keeping operations smooth, accessible, and safe.

---

## Features

### 1. Crowd Monitor & XAI Recommendations
* **Real-time Zone Occupancy**: Dynamic monitoring of stadium zones (Z-A1, Z-B1, etc.) indicating when capacities cross critical safety thresholds (e.g. 80% occupancy).
* **Diversion Recommendations**: Intelligent routing to redirect fans from overcrowded zones to nearby empty zones and open gates.
* **XAI Reasoning Trace**: Detailed step-by-step logic detailing *why* the AI recommends specific diversions.
* **Broadcast Megaphone Scripts**: Instant multilingually adapted megaphone scripts ready for volunteer use.

### 2. Contextual Multilingual Translator
* **Auto-Language Detection**: Detects language of input messages.
* **Tone & Urgency Classification**: Automatically classifies the message (e.g., Casual, Standard, Frantic, Medical Emergency).
* **Cultural Context Notes**: Provides key tips for cultural nuances (e.g., Arabic regional dialects, local stadium terms).
* **Voice Simulation**: Built-in Text-to-Speech (TTS) for megaphone readouts.

### 3. Accessibility Router
* **Step-Free Pathfinder**: Graph-based routing that bypasses stairs, escalators, and obstacles, showing wheelchair-friendly routes.
* **Turn-by-Turn Visual Directives**: Easy-to-follow directions with distance and walk-time estimates.
* **Real-time Captioning Simulation**: Pushes text-based announcements for deaf and Hard-of-Hearing (HoH) fans.

### 4. Evaluator Testing Panel
* **CSV Bulk Upload**: Allows testing of the AI system by uploading telemetry data in bulk.
* **Interactive Preview**: Review the telemetry grid before triggering the XAI Engine.

### 5. Live Firebase Realtime Sync
* **SSE Stream**: Server-Sent Events (SSE) provide simulated live synchronization of gate and zone alerts.
* **Event Log**: Review historical stadium status adjustments in real-time.

---

## Tech Stack

* **Frontend**: React + Vite (Vanilla CSS, CSS Custom Properties, Leaflet.js maps)
* **Backend**: Python FastAPI (Uvicorn, Pydantic, Server-Sent Events)
* **Fidelity Simulation**: Mock Firebase DB, mock Maps API, and simulated Gemini AI models for out-of-the-box operation without requiring external API keys.

---

## Directory Structure

```
C:\Users\grao3\Downloads\fifa/
├── backend/               # FastAPI Backend
│   ├── main.py            # API Entrypoint
│   ├── requirements.txt   # Python Dependencies
│   ├── routers/           # Endpoint handlers (crowd, translate, accessibility, firebase)
│   └── services/          # Business logic (zone_search, xai_engine, translator, accessibility, firebase_sim)
├── frontend/              # Vite + React Frontend
│   ├── src/               # React Components & Panels
│   │   ├── features/      # Feature modules (crowd, translate, accessibility, evaluator, firebase)
│   │   ├── components/    # Shared components (StadiumMap, GaugeChart, StatusBadge, CSVUploader)
│   │   ├── App.jsx        # Routing & Layout
│   │   └── index.css      # Design system & Styling
│   ├── vite.config.js     # Dev server & proxy settings
│   └── package.json       # Frontend dependencies
├── data/                  # Sample CSVs
│   └── sample_telemetry.csv
└── README.md              # Documentation (This file)
```

---

## Quickstart Guide

### 1. Run the Backend
Ensure you have Python 3.13+ installed.

```bash
cd backend
python -m pip install -r requirements.txt
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```
The interactive Swagger API documentation will be available at: [http://127.0.0.1:8000/api/docs](http://127.0.0.1:8000/api/docs)

### 2. Run the Frontend
Vite is used for quick local development.

```bash
cd frontend
npm install
npm run dev
```
Open [http://localhost:5173](http://localhost:5173) in your browser. (If port `5173` is in use, Vite will automatically boot on `5174`).

---

## Evaluator Testing Guide

1. Navigate to the **Evaluator Testing** tab.
2. Click **Download Sample CSV** or use the pre-built CSV located at: `data/sample_telemetry.csv`.
3. Drag and drop `sample_telemetry.csv` into the uploader area.
4. Click **Run AI Analysis** to trigger the XAI Crowd Reasoner.
5. Expand the cards to inspect the detailed reasoning steps, target gates, and translated megaphone scripts.
