"""
VibePilot — Contextual Multilingual Translation Engine
Detects tone/urgency, adapts translation register, and supports regional dialects.
Generates localized megaphone announcement scripts.
"""

from typing import Dict, Optional
from datetime import datetime


# ─── Language Registry ────────────────────────────────────────────────────────

SUPPORTED_LANGUAGES = {
    "en": "English",
    "es": "Spanish",
    "pt": "Portuguese",
    "ar": "Arabic (MSA)",
    "ar_MA": "Moroccan Arabic (Darija)",
    "fr": "French",
    "de": "German",
    "ja": "Japanese",
    "ko": "Korean",
    "zh": "Chinese (Mandarin)",
}

# Keywords that signal urgency/emergency context
EMERGENCY_KEYWORDS = {
    "en": ["help", "emergency", "hurt", "injured", "medical", "doctor", "ambulance", "bleeding", "unconscious", "heart", "attack", "breathing", "choking", "fallen", "fire", "lost child", "missing"],
    "es": ["ayuda", "emergencia", "herido", "médico", "doctor", "ambulancia", "sangre", "inconsciente", "corazón", "fuego", "niño perdido"],
    "pt": ["ajuda", "emergência", "ferido", "médico", "doutor", "ambulância", "sangue", "inconsciente", "fogo", "criança perdida"],
    "ar": ["مساعدة", "طوارئ", "جريح", "طبيب", "إسعاف", "دم", "قلب", "حريق", "طفل مفقود"],
    "fr": ["aide", "urgence", "blessé", "médecin", "docteur", "ambulance", "sang", "inconscient", "feu", "enfant perdu"],
}

# Common stadium phrases with translations
PHRASE_TRANSLATIONS = {
    "where is the bathroom": {
        "es": "¿Dónde está el baño?",
        "pt": "Onde fica o banheiro?",
        "ar": "أين الحمام؟",
        "ar_MA": "فين التواليت؟",
        "fr": "Où sont les toilettes ?",
    },
    "i need medical help": {
        "es": "¡Necesito ayuda médica!",
        "pt": "Preciso de ajuda médica!",
        "ar": "أحتاج مساعدة طبية!",
        "ar_MA": "خصني طبيب! عافاك عاونّي!",
        "fr": "J'ai besoin d'aide médicale !",
    },
    "where is my seat": {
        "es": "¿Dónde está mi asiento?",
        "pt": "Onde é o meu lugar?",
        "ar": "أين مقعدي؟",
        "ar_MA": "فين البلاصة ديالي؟",
        "fr": "Où est ma place ?",
    },
    "where is the exit": {
        "es": "¿Dónde está la salida?",
        "pt": "Onde é a saída?",
        "ar": "أين المخرج؟",
        "ar_MA": "فين الخروج؟",
        "fr": "Où est la sortie ?",
    },
}


def detect_language(text: str) -> Dict:
    """
    Simulated language detection with confidence scoring.
    In production, this would use Google Cloud Translation API's detectLanguage.
    """
    text_lower = text.lower().strip()
    
    # Simple heuristic detection based on character sets and keywords
    if any(c in text for c in "أبتثجحخدذرزسشصضطظعغفقكلمنهوي"):
        # Check for Moroccan Darija indicators
        darija_markers = ["فين", "كيفاش", "بغيت", "عافاك", "ليكم", "ديالي", "واش", "خصني", "بزاف"]
        if any(marker in text for marker in darija_markers):
            return {"language": "ar_MA", "name": "Moroccan Arabic (Darija)", "confidence": 0.88}
        return {"language": "ar", "name": "Arabic (MSA)", "confidence": 0.85}
    
    spanish_markers = ["dónde", "está", "ayuda", "necesito", "por favor", "baño", "emergencia", "señor"]
    if any(marker in text_lower for marker in spanish_markers):
        return {"language": "es", "name": "Spanish", "confidence": 0.87}
    
    portuguese_markers = ["onde", "preciso", "ajuda", "banheiro", "obrigado", "emergência", "senhor"]
    if any(marker in text_lower for marker in portuguese_markers):
        return {"language": "pt", "name": "Portuguese", "confidence": 0.84}
    
    french_markers = ["où", "toilettes", "besoin", "s'il", "merci", "urgence", "monsieur", "aidez"]
    if any(marker in text_lower for marker in french_markers):
        return {"language": "fr", "name": "French", "confidence": 0.86}
    
    return {"language": "en", "name": "English", "confidence": 0.92}


def detect_urgency(text: str, detected_lang: str) -> Dict:
    """
    Analyzes text for tone and urgency level.
    Differentiates casual requests from medical emergencies.
    """
    text_lower = text.lower()
    
    # Check against all language emergency keywords
    emergency_score = 0
    matched_keywords = []
    
    for lang, keywords in EMERGENCY_KEYWORDS.items():
        for keyword in keywords:
            if keyword in text_lower:
                emergency_score += 1
                matched_keywords.append(keyword)
    
    # Check for urgency intensifiers
    intensifiers = ["!", "please help", "now", "quickly", "hurry", "fast", "urgent", "dying",
                    "¡", "rápido", "عاجل", "بسرعة", "vite"]
    for intensifier in intensifiers:
        if intensifier in text_lower:
            emergency_score += 0.5
    
    # Classify
    if emergency_score >= 2:
        return {
            "level": "emergency",
            "label": "🔴 MEDICAL EMERGENCY",
            "tone": "urgent",
            "matched_keywords": matched_keywords,
            "action_required": "Immediately dispatch medical team. Prioritize routing. Use urgent tone in all communications.",
            "priority_routing": True
        }
    elif emergency_score >= 1:
        return {
            "level": "elevated",
            "label": "🟡 ELEVATED CONCERN",
            "tone": "firm_helpful",
            "matched_keywords": matched_keywords,
            "action_required": "Attend promptly. May require medical or security follow-up.",
            "priority_routing": False
        }
    else:
        return {
            "level": "standard",
            "label": "🟢 STANDARD REQUEST",
            "tone": "friendly_informational",
            "matched_keywords": [],
            "action_required": "Provide helpful, friendly assistance.",
            "priority_routing": False
        }


def translate_text(text: str, target_language: str, source_language: str = None) -> Dict:
    """
    Contextual translation engine that adapts tone based on urgency detection.
    
    For Moroccan Arabic: Uses regional Darija register for faster comprehension.
    For emergencies: Adapts tone to urgent, clear, directive language.
    """
    # Auto-detect source language if not provided
    if not source_language:
        detection = detect_language(text)
        source_language = detection["language"]
    else:
        detection = {"language": source_language, "name": SUPPORTED_LANGUAGES.get(source_language, source_language), "confidence": 1.0}
    
    # Detect urgency
    urgency = detect_urgency(text, source_language)
    
    # Check for known phrase translations first
    text_lower = text.lower().strip().rstrip("?!.")
    translation = None
    for phrase, translations in PHRASE_TRANSLATIONS.items():
        if phrase in text_lower or text_lower in phrase:
            if target_language in translations:
                translation = translations[target_language]
                break
    
    # Generate contextual translation if no exact match
    if not translation:
        translation = _generate_contextual_translation(text, source_language, target_language, urgency)
    
    # Build response
    result = {
        "original_text": text,
        "translated_text": translation,
        "source_language": detection,
        "target_language": {
            "code": target_language,
            "name": SUPPORTED_LANGUAGES.get(target_language, target_language)
        },
        "urgency": urgency,
        "cultural_notes": _get_cultural_notes(source_language, target_language, urgency["level"]),
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }
    
    return result


def generate_announcement(text: str, context: str = "general", target_languages: list = None) -> Dict:
    """
    Generates a localized megaphone announcement script in multiple languages.
    Adapts tone based on context (general, emergency, crowd_control, accessibility).
    """
    if target_languages is None:
        target_languages = ["en", "es", "ar", "ar_MA", "pt", "fr"]
    
    urgency = detect_urgency(text, "en")
    
    scripts = {}
    for lang in target_languages:
        if lang == "en":
            scripts[lang] = _format_announcement(text, "en", urgency["level"], context)
        else:
            translated = _generate_contextual_translation(text, "en", lang, urgency)
            scripts[lang] = _format_announcement(translated, lang, urgency["level"], context)
    
    return {
        "context": context,
        "urgency": urgency,
        "scripts": scripts,
        "delivery_order": _get_delivery_order(target_languages, urgency["level"]),
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }


import urllib.request
import urllib.parse
import json

def _translate_via_api(text: str, source_lang: str, target_lang: str) -> Optional[str]:
    """Helper to query the free Google Translate API endpoint."""
    # Map ar_MA (Darija) to ar (MSA) for the Google API
    api_target = "ar" if target_lang == "ar_MA" else target_lang
    api_source = "ar" if source_lang == "ar_MA" else source_lang
    
    try:
        q = urllib.parse.quote(text)
        url = f"https://translate.googleapis.com/translate_a/single?client=gtx&sl={api_source}&tl={api_target}&dt=t&q={q}"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=3.0) as response:
            data = json.loads(response.read().decode("utf-8"))
            if data and data[0]:
                translated_parts = [part[0] for part in data[0] if part[0]]
                translated_text = "".join(translated_parts)
                
                # If target is Moroccan Darija, post-process MSA translation
                if target_lang == "ar_MA" and api_target == "ar":
                    translated_text = _convert_msa_to_darija(translated_text)
                
                return translated_text
    except Exception:
        # Fallback silently to offline translations on network error/timeout
        pass
    return None


def _convert_msa_to_darija(msa_text: str) -> str:
    """Simple rule-based substitution to morph MSA to Moroccan Arabic (Darija)."""
    substitutions = {
        "أين": "فين",
        "ماذا": "شنو",
        "كيف": "كيفاش",
        "أريد": "بغيت",
        "من فضلك": "عافاك",
        "من فضلكم": "عافاكم",
        "شكرا": "شكرا بزاف",
        "الحمام": "التواليت",
        "المرحاض": "التواليت",
        "دورات المياه": "التواليت",
        "الخروج": "الخروج",
        "مخرج": "مخرج",
        "أحتاج": "خصني",
        "طبيب": "طبيب",
        "أرجوكم": "عافاكم",
        "هنا": "هنايا",
        "هناك": "لهيه",
        "الآن": "دابا",
        "بسرعة": "دغيا",
        "تكلم": "هضر",
        "يتكلم": "يهضر",
        "كثير": "بزاف",
        "كثيرا": "بزاف",
    }
    words = msa_text.split()
    converted_words = []
    for word in words:
        clean_word = word.strip("؟?!.،,")
        matched = False
        for k, v in substitutions.items():
            if clean_word == k:
                # Keep punctuation structure if present
                prefix = word[:word.index(clean_word)] if clean_word in word else ""
                suffix = word[word.index(clean_word)+len(clean_word):] if clean_word in word else ""
                converted_words.append(f"{prefix}{v}{suffix}")
                matched = True
                break
        if not matched:
            converted_words.append(word)
    return " ".join(converted_words)


def _generate_contextual_translation(text: str, source: str, target: str, urgency: Dict) -> str:
    """
    Generates contextual translations with tone adaptation.
    Uses real-time Google Translate API with pre-defined database fallback.
    """
    # 1. Try real-time Google Translate API first to ensure dynamic operation
    api_translation = _translate_via_api(text, source, target)
    if api_translation:
        return api_translation

    # 2. Database Fallback (if offline or API fails)
    tone = urgency.get("tone", "friendly_informational")
    text_lower = text.lower()
    
    # Contextual translation mappings for common stadium scenarios
    translations_db = {
        "es": {
            "friendly_informational": {
                "default": f"[Traducción] {text}",
                "bathroom": "Los baños están al final del pasillo, a la derecha. ¡Están bien señalizados!",
                "seat": "Su asiento está en la sección indicada en su boleto. Siga las señales en el pasillo.",
                "food": "Hay puestos de comida en el concurso principal, justo subiendo las escaleras.",
                "exit": "La salida más cercana está señalizada con luces verdes. Siga las flechas.",
                "gate": "La puerta que busca está al otro lado del estadio. Siga las indicaciones de los voluntarios.",
            },
            "urgent": {
                "default": f"¡URGENTE! {text}",
                "medical": "¡ATENCIÓN! Necesitamos asistencia médica inmediata. Por favor, despejen el área.",
                "evacuation": "¡EVACUACIÓN! Diríjanse a la salida más cercana de manera ordenada. Sigan a los voluntarios.",
            }
        },
        "pt": {
            "friendly_informational": {
                "default": f"[Tradução] {text}",
                "bathroom": "Os banheiros ficam no final do corredor, à direita. São bem sinalizados!",
                "seat": "Seu assento fica na seção indicada no ingresso. Siga as placas no corredor.",
                "exit": "A saída mais próxima está sinalizada com luzes verdes. Siga as setas.",
            },
            "urgent": {
                "default": f"URGENTE! {text}",
                "medical": "ATENÇÃO! Precisamos de assistência médica imediata. Por favor, liberem a área.",
            }
        },
        "ar": {
            "friendly_informational": {
                "default": f"[ترجمة] {text}",
                "bathroom": "دورات المياه في نهاية الممر على اليمين. مع اللوحات الإرشادية.",
                "seat": "مقعدك في القسم المحدد على تذكرتك. اتبع اللوحات في الممر.",
                "exit": "أقرب مخرج مُشار إليه بأضواء خضراء. اتبع الأسهم.",
            },
            "urgent": {
                "default": f"عاجل! {text}",
                "medical": "انتباه! نحتاج مساعدة طبية فورية. يرجى إخلاء المنطقة.",
            }
        },
        "ar_MA": {
            "friendly_informational": {
                "default": f"[ترجمة] {text}",
                "bathroom": "التواليت فآخر الكولوار على اليمين. ساهل تلقاه!",
                "seat": "البلاصة ديالك فالقسم اللي مكتوب فالبيي ديالك. تبع الپانو.",
                "exit": "أقرب خروج فيه الضو الخضر. تبع السهام.",
            },
            "urgent": {
                "default": f"ضروري دابا! {text}",
                "medical": "عافاكم! خصنا طبيب دابا دابا! فرّگو البلاصة عافاكم!",
            }
        },
        "fr": {
            "friendly_informational": {
                "default": f"[Traduction] {text}",
                "bathroom": "Les toilettes sont au bout du couloir, à droite. Elles sont bien indiquées !",
                "seat": "Votre place est dans la section indiquée sur votre billet. Suivez les panneaux.",
                "exit": "La sortie la plus proche est indiquée par des lumières vertes. Suivez les flèches.",
            },
            "urgent": {
                "default": f"URGENT ! {text}",
                "medical": "ATTENTION ! Nous avons besoin d'une assistance médicale immédiate. Veuillez dégager la zone.",
            }
        }
    }
    
    # Determine context from text
    context_key = "default"
    if any(w in text_lower for w in ["bathroom", "restroom", "toilet", "baño", "toilettes", "تواليت"]):
        context_key = "bathroom"
    elif any(w in text_lower for w in ["seat", "section", "asiento", "place", "مقعد"]):
        context_key = "seat"
    elif any(w in text_lower for w in ["food", "eat", "drink", "comida", "manger"]):
        context_key = "food"
    elif any(w in text_lower for w in ["exit", "leave", "sortie", "salida", "مخرج"]):
        context_key = "exit"
    elif any(w in text_lower for w in ["gate", "puerta", "porte", "باب"]):
        context_key = "gate"
    elif any(w in text_lower for w in ["medical", "doctor", "help", "hurt", "emergency"]):
        context_key = "medical"
    elif any(w in text_lower for w in ["evacuate", "evacuation"]):
        context_key = "evacuation"
    
    if target in translations_db:
        tone_key = tone if tone in translations_db[target] else "friendly_informational"
        tone_dict = translations_db[target].get(tone_key, translations_db[target]["friendly_informational"])
        return tone_dict.get(context_key, tone_dict.get("default", f"[{target}] {text}"))
    
    return f"[{target}] {text}"


def _format_announcement(text: str, lang: str, urgency_level: str, context: str) -> str:
    """Formats an announcement with appropriate prefix and structure."""
    prefixes = {
        "en": {"emergency": "⚠️ EMERGENCY ANNOUNCEMENT:", "standard": "📢 Attention please:"},
        "es": {"emergency": "⚠️ ANUNCIO DE EMERGENCIA:", "standard": "📢 Atención por favor:"},
        "pt": {"emergency": "⚠️ ANÚNCIO DE EMERGÊNCIA:", "standard": "📢 Atenção, por favor:"},
        "ar": {"emergency": "⚠️ إعلان طوارئ:", "standard": "📢 انتباه من فضلكم:"},
        "ar_MA": {"emergency": "⚠️ حالة طوارئ:", "standard": "📢 عافاكم الانتباه:"},
        "fr": {"emergency": "⚠️ ANNONCE D'URGENCE :", "standard": "📢 Attention s'il vous plaît :"},
    }
    
    level_key = "emergency" if urgency_level == "emergency" else "standard"
    prefix = prefixes.get(lang, prefixes["en"]).get(level_key, "📢")
    
    return f"{prefix} {text}"


def _get_cultural_notes(source: str, target: str, urgency: str) -> list:
    """Returns cultural/contextual notes for the translation."""
    notes = []
    
    if target == "ar_MA":
        notes.append("Using Moroccan Darija register for speed of comprehension. Avoiding formal MSA which may slow communication with stressed tourists.")
    
    if target == "ar" and urgency != "emergency":
        notes.append("Using Modern Standard Arabic (فصحى). For Moroccan fans, consider switching to Darija for faster communication.")
    
    if target == "es":
        notes.append("Using neutral Latin American Spanish. Adjust for regional variations if specific nationality is known.")
    
    if target == "pt":
        notes.append("Using Brazilian Portuguese (most common among World Cup attendees). European Portuguese speakers will understand.")
    
    if urgency == "emergency":
        notes.append("EMERGENCY TONE ACTIVE: Translation uses direct, commanding language. Medical terminology prioritized over politeness.")
    
    return notes


def _get_delivery_order(languages: list, urgency: str) -> list:
    """Determines the optimal announcement delivery order based on urgency."""
    if urgency == "emergency":
        # In emergencies, English first (international standard), then most common languages
        priority = ["en", "es", "ar", "ar_MA", "pt", "fr"]
    else:
        # Standard order: dominant local language first
        priority = ["en", "es", "pt", "ar", "ar_MA", "fr"]
    
    return [lang for lang in priority if lang in languages]
