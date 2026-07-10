# VibePilot: The Generative AI Volun-tech Co-pilot

VibePilot is the flagship real-time crowd management and volunteer orchestration co-pilot built for the **FIFA World Cup 2026**. Designed specifically for the **Stadium Volunteer** persona, VibePilot replaces rigid rules-based logic with dynamic, explainable reasoning to manage massive crowds, translate languages contextually based on emotional urgency, and plan inclusive, step-free routes for disabled fans.

---

## Key Features

1. **Mobile-First Stadium Operations Dashboard**: High-fidelity, dark-mode, glassmorphism dashboard optimized for volunteers handling extreme venue conditions.
2. **Explainable AI (XAI) Crowd Engine**: Analyzes real-time zone capacities and gate throughputs. Automatically identifies crowd surges and details *why* diversions are recommended.
3. **High-Efficiency Search Module**: Uses **Binary Search (O(log n))** to look up stadium zones and gate statuses from sorted lists, bypassing linear scans to minimize system latency.
4. **Contextual Multilingual Translation**: Detects message urgency (standard query vs. medical emergency) to adapt translation registers. Supports **Moroccan Arabic (Darija)** and generates multi-language megaphone scripts.
5. **Accessibility Pathfinding**: Features a graph-based pathfinder (Dijkstra) that dynamically filters out stairs and escalators to compute step-free routes.
6. **Real-time Captioning**: Simulates acoustic venue announcements as visual alerts for deaf or hard-of-hearing fans.
7. **Evaluator Testing Panel**: Drag-and-drop CSV uploader to test the AI crowd reasoning engine with custom venue telemetry.
8. **Simulated Firebase Sync**: Simulates real-time synchronization between frontline megaphone-equipped volunteers and the Central Ops Command.

---

## Project Structure

```
c:\Users\grao3\Downloads\fifa\
├── backend/               # FastAPI backend
│   ├── main.py            # API Entry Point
│   ├── requirements.txt   # Python Dependencies
│   ├── services/
│   │   ├── zone_search.py  # Binary Search Engine & Data Invariant
│   │   ├── xai_engine.py   # Explainable AI & Prompt Orchestrator
│   │   ├── translator.py   # Translation & Tone Classifier
│   │   ├── accessibility.py # Pathfinder & Captioning Simulator
│   │   └── firebase_sim.py # Firebase Realtime DB Simulator
│   └── routers/           # API Routers
├── frontend/              # Vite + React frontend
│   ├── src/               # React Codebase
│   │   ├── components/    # Reusable Layout & Nav Components
│   │   ├── features/      # Feature panels (Crowd, Translate, Access, Evaluator, Sync)
│   │   └── index.css      # Core Design System
│   └── vite.config.js     # Dev Server & Proxy Settings
└── data/
    └── sample_telemetry.csv # Test CSV Telemetry
```

---

## Getting Started

### Prerequisites

- Node.js (v18+)
- Python (v3.9+)

### Installation & Setup

1. **Clone and Navigate**:
   ```bash
   cd c:\Users\grao3\Downloads\fifa
   ```

2. **Setup Backend**:
   ```bash
   cd backend
   pip install -r requirements.txt
   python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
   ```
   The backend API will run on `http://localhost:8000` with interactive Swagger docs at `http://localhost:8000/api/docs`.

3. **Setup Frontend**:
   In a separate terminal window:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
   The frontend dashboard will run on `http://localhost:5173` (or the next available port, e.g. `http://localhost:5174`).

---

## Evaluator CSV Schema

To test the Evaluator panel, upload a CSV containing stadium telemetry matching this format:

```csv
Zone_ID,Current_Occupancy,Max_Capacity,Language_Detected,Special_Assistance_Required
Z-A1,9500,10000,Moroccan_Arabic,No
Z-B1,8200,10000,Spanish,Yes
Z-C1,4500,10000,English,No
```

You can download a pre-configured sample CSV directly from the **Evaluator** panel interface inside the app.

---

## Algorithmic Integrity & Binary Search Invariant

To satisfy the O(log n) efficiency constraint, all zone lookup records and gate statistics are pre-sorted by their string identifiers (`id`) during backend ingestion. Under the hood, `find_stadium_zone` and `find_gate_status` implement standard binary search partitions:

$$\text{Complexity: } O(\log n)$$

This ensures instant response times during peak arrival surges of 90,000+ fans.

---

## Google Cloud Deployment

The backend is structured for seamless Dockerization and containerized deployment to **Google Cloud Run**, with simulated real-time Firebase SSE syncing for zero-latency operational coordination.
