"""
VibePilot — The Generative AI Volun-tech Co-pilot
FastAPI Backend Server

FIFA World Cup 2026 Stadium Operations Intelligence Platform.
Structured for Google Cloud Run deployment.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from .routers import crowd, translate, accessibility, firebase

app = FastAPI(
    title="VibePilot API",
    description="The Generative AI Volun-tech Co-pilot for FIFA World Cup 2026. "
                "Provides crowd management reasoning, multilingual translation, "
                "accessibility routing, and real-time state sync.",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

# CORS — allow frontend dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount API routers
app.include_router(crowd.router)
app.include_router(translate.router)
app.include_router(accessibility.router)
app.include_router(firebase.router)


@app.get("/api/health")
async def health_check():
    """Health check endpoint for Cloud Run readiness probes."""
    return {
        "status": "healthy",
        "service": "VibePilot API",
        "version": "1.0.0",
        "platform": "FIFA World Cup 2026",
        "features": [
            "crowd_management",
            "xai_reasoning",
            "multilingual_translation",
            "accessibility_routing",
            "firebase_realtime_sync"
        ]
    }


@app.get("/api")
async def api_root():
    """API root — lists all available endpoints."""
    return {
        "service": "VibePilot — The Generative AI Volun-tech Co-pilot",
        "version": "1.0.0",
        "endpoints": {
            "crowd": {
                "GET /api/crowd/zones": "List all zones with occupancy",
                "GET /api/crowd/zones/{zone_id}": "Binary search zone lookup (O(log n))",
                "GET /api/crowd/gates": "List all gates with status",
                "GET /api/crowd/gates/{gate_id}": "Binary search gate lookup (O(log n))",
                "POST /api/crowd/analyze": "Upload CSV for XAI analysis",
                "GET /api/crowd/analyze/live": "Run XAI on live data",
            },
            "translate": {
                "GET /api/translate/languages": "List supported languages",
                "POST /api/translate": "Contextual translation",
                "POST /api/translate/detect": "Language & urgency detection",
                "POST /api/translate/announcement": "Generate megaphone scripts",
            },
            "accessibility": {
                "GET /api/accessibility/locations": "List all locations",
                "POST /api/accessibility/route": "Find accessible route",
                "GET /api/accessibility/captioning": "Real-time captioning feed",
            },
            "firebase": {
                "GET /api/firebase/state": "Full state snapshot",
                "POST /api/firebase/update": "Push state update",
                "POST /api/firebase/alert": "Push alert",
                "POST /api/firebase/simulate/surge": "Simulate crowd surge",
                "GET /api/firebase/stream": "SSE real-time stream",
            },
            "docs": {
                "GET /api/docs": "Interactive API docs (Swagger)",
                "GET /api/redoc": "API documentation (ReDoc)",
            }
        }
    }
