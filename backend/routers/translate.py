"""
VibePilot — Translation API Router
Endpoints for contextual multilingual translation and megaphone script generation.
"""

from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional, List
from ..services.translator import (
    translate_text, generate_announcement,
    detect_language, detect_urgency,
    SUPPORTED_LANGUAGES
)

router = APIRouter(prefix="/api/translate", tags=["Multilingual Translation"])


class TranslateRequest(BaseModel):
    text: str
    target_language: str = "en"
    source_language: Optional[str] = None


class AnnouncementRequest(BaseModel):
    text: str
    context: str = "general"  # general, emergency, crowd_control, accessibility
    target_languages: Optional[List[str]] = None


@router.get("/languages")
async def list_languages():
    """Returns all supported languages."""
    return {
        "languages": [
            {"code": code, "name": name}
            for code, name in SUPPORTED_LANGUAGES.items()
        ],
        "total": len(SUPPORTED_LANGUAGES)
    }


@router.post("/detect")
async def detect_text_language(request: TranslateRequest):
    """Detects the language of input text."""
    detection = detect_language(request.text)
    urgency = detect_urgency(request.text, detection["language"])
    return {
        "text": request.text,
        "detected_language": detection,
        "urgency_assessment": urgency
    }


@router.post("")
async def translate(request: TranslateRequest):
    """
    Contextual translation with tone/urgency adaptation.
    Detects urgency (casual vs. medical emergency) and adapts translation register.
    For Moroccan Arabic: uses Darija register for speed of comprehension.
    """
    result = translate_text(
        text=request.text,
        target_language=request.target_language,
        source_language=request.source_language
    )
    return result


@router.post("/announcement")
async def create_announcement(request: AnnouncementRequest):
    """
    Generates a localized megaphone announcement script in multiple languages.
    Adapts tone based on context (general, emergency, crowd_control, accessibility).
    """
    result = generate_announcement(
        text=request.text,
        context=request.context,
        target_languages=request.target_languages
    )
    return result
