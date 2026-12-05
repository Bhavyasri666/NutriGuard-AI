"""Shared Gemini client and translation helpers for NutriGuard AI.

Supports either:
1) Gemini Developer API with GEMINI_API_KEY / GOOGLE_API_KEY, or
2) Google Cloud Vertex AI when GOOGLE_GENAI_USE_VERTEXAI=true and
   GOOGLE_CLOUD_PROJECT + GOOGLE_CLOUD_LOCATION are configured.

The client is reused and is deliberately not closed after each request.
"""

import os
from functools import lru_cache

from dotenv import load_dotenv
from google import genai

load_dotenv()


def get_gemini_model():
    """Return the configured Gemini text/audio-understanding model."""
    return os.getenv("GEMINI_MODEL", "gemini-2.0-flash").strip()


@lru_cache(maxsize=1)
def get_gemini_client():
    """Create one reusable Gemini or Vertex AI client for the Streamlit process."""
    use_vertex = os.getenv("GOOGLE_GENAI_USE_VERTEXAI", "false").strip().lower() in {
        "1", "true", "yes", "on"
    }

    if use_vertex:
        project = os.getenv("GOOGLE_CLOUD_PROJECT", "").strip()
        location = os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1").strip()
        if not project:
            raise RuntimeError(
                "Vertex AI is enabled, but GOOGLE_CLOUD_PROJECT is missing from .env."
            )
        return genai.Client(vertexai=True, project=project, location=location)

    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError(
            "Gemini API key not found. Add GEMINI_API_KEY=your_key to the .env file."
        )
    return genai.Client(api_key=api_key)


def translate_texts(items, target_language="Telugu"):
    """Translate a list of short strings while preserving numbers and units."""
    if not items:
        return []

    client = get_gemini_client()
    model = get_gemini_model()
    language = target_language or "Telugu"
    translated = []

    for item in items:
        text = str(item)
        if not text.strip():
            translated.append(text)
            continue
        prompt = (
            f"Translate the following text into {language}. Preserve all numbers, "
            "measurements, ingredient names, product names and units. Return only "
            "the translated text, without explanations:\n\n" + text
        )
        response = client.models.generate_content(model=model, contents=prompt)
        result = (response.text or "").strip()
        translated.append(result if result else text)

    return translated


def answer_voice_question(audio_bytes, mime_type="audio/wav", language="same", context=None):
    """Transcribe an audio question and answer it in the spoken language."""
    from google.genai import types

    client = get_gemini_client()
    audio_part = types.Part.from_bytes(data=audio_bytes, mime_type=mime_type)
    prompt = (
        "You are NutriGuard AI, a careful food-label and nutrition assistant. "
        "Listen to the audio, transcribe the question faithfully, and answer in "
        "the same language spoken by the user. Do not invent food-label values. "
        "Do not diagnose disease or replace a clinician. Return only JSON with "
        "the keys question and answer. If unclear, say so.\nContext: "
        + str(context or {})
    )
    response = client.models.generate_content(
        model=get_gemini_model(),
        contents=[prompt, audio_part],
        config={"response_mime_type": "application/json"},
    )
    return response.text or ""
