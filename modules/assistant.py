
import os
import re
from io import BytesIO

from dotenv import load_dotenv
from google import genai
from google.genai import types
from gtts import gTTS


load_dotenv()


def get_gemini_client():

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError("GEMINI_API_KEY not found in .env file.")

    return genai.Client(api_key=api_key)


def get_gemini_model():

    return os.getenv("GEMINI_MODEL", "gemini-2.0-flash")


# TEXT QUESTION TO GEMINI
def food_assistant(question, context=""):

    client = get_gemini_client()

    prompt = f"""
You are NutriGuard AI, an educational food and nutrition assistant.

User question:
{question}

Scanned food information:
{context if context else "No scanned product information available."}

Instructions:

1. Understand the user's question.
2. Detect the language used by the user.
3. If the question is in Telugu, answer completely in Telugu.
4. If the question is in English, answer in English.
5. Give a clear, useful and understandable answer.
6. Use scanned product information when relevant.
7. Never invent ingredient or nutrition values.
8. Explain possible benefits and concerns accurately.
9. Do not provide medical diagnoses.
10. If information is missing, clearly mention it.
11. Keep the answer natural and easy to understand.
"""

    response = client.models.generate_content(
        model=get_gemini_model(),
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.3
        )
    )

    answer = (response.text or "").strip()

    if not answer:
        raise RuntimeError("Gemini returned an empty answer.")

    return answer


# TEXT ANSWER TO VOICE
def generate_voice_answer(text):

    if not text.strip():
        return None

    # Detect Telugu characters
    is_telugu = bool(
        re.search(r"[\u0C00-\u0C7F]", text)
    )

    language = "te" if is_telugu else "en"

    audio_buffer = BytesIO()

    tts = gTTS(
        text=text,
        lang=language,
        slow=False
    )

    tts.write_to_fp(audio_buffer)

    audio_buffer.seek(0)

    return audio_buffer
