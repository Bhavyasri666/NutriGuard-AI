
import os
import re
import json

import pytesseract
from PIL import Image
from dotenv import load_dotenv
from google import genai
from google.genai import types


load_dotenv()

# Tesseract OCR path
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

ALLERGENS = [
    "milk", "peanut", "nuts", "soy", "wheat",
    "gluten", "egg", "fish", "shellfish", "sesame"
]

WARNING_INGREDIENTS = [
    "high fructose corn syrup",
    "partially hydrogenated oil",
    "artificial sweetener",
    "sodium benzoate"
]


def get_gemini_client():

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError("GEMINI_API_KEY not found in .env file.")

    return genai.Client(api_key=api_key)


def get_gemini_model():

    return os.getenv("GEMINI_MODEL", "gemini-2.0-flash")


# OCR TEXT EXTRACTION
def extract_text(image):

    img = Image.open(image).convert("RGB")

    text = pytesseract.image_to_string(
        img,
        config="--psm 6"
    )

    return text.strip()


# BASIC INGREDIENT AND ALLERGEN DETECTION
def analyze_ingredients(text, user_allergies=""):

    lower_text = text.lower()

    found_allergens = [
        item for item in ALLERGENS
        if item in lower_text
    ]

    personal_allergies = [
        item.strip().lower()
        for item in user_allergies.split(",")
        if item.strip()
    ]

    personal_alerts = [
        item for item in personal_allergies
        if re.search(
            r"\b" + re.escape(item) + r"\b",
            lower_text
        )
    ]

    warnings = [
        item for item in WARNING_INGREDIENTS
        if item in lower_text
    ]

    return {
        "allergens": found_allergens,
        "personal_alerts": personal_alerts,
        "warnings": warnings,
        "ingredients_text": text
    }


# GEMINI INGREDIENT ANALYSIS
def analyze_with_gemini(text, user_allergies=""):

    if not text.strip():
        raise ValueError("No readable text found in the image.")

    client = get_gemini_client()

    prompt = f"""
You are NutriGuard AI, a food label analysis assistant.

Analyze the following OCR-extracted food label.

OCR TEXT:
{text}

USER ALLERGIES:
{user_allergies if user_allergies else "Not provided"}

Instructions:

1. Identify the product name and brand if available.
2. Identify every ingredient that can be reliably read.
3. Explain each ingredient separately.
4. Give a short description of its purpose in the food.
5. Explain possible benefits, if supported by evidence.
6. Explain possible health concerns without exaggeration.
7. Identify possible allergens.
8. Identify added sugars, excess sodium, and concerning ingredients
   only when supported by the label.
9. Give a health score from 0 to 100.
10. Explain why you assigned that score.
11. Do not invent ingredients or nutrition values.
12. If information is unclear, mention that it could not be read.
13. Do not give medical diagnoses.
14. A score is an educational estimate, not a medical assessment.
15. Do not assume that an ingredient is harmful just because it is
    artificial or unfamiliar.

Scoring guidance:
- Consider ingredient quality, added sugar, sodium, and other
  label information that is actually available.
- Missing information must not automatically receive a bad score.
- Explain limitations when nutrition facts are unavailable.

Return ONLY valid JSON in this structure:

{{
  "product_name": "Product name or Not detected",
  "brand": "Brand or Not detected",
  "health_score": 0,
  "health_status": "Moderate",
  "summary": "Short explanation",
  "ingredients": [
    {{
      "name": "Ingredient name",
      "purpose": "Why it is used",
      "benefits": "Possible benefits",
      "concerns": "Possible concerns",
      "assessment": "Neutral explanation"
    }}
  ],
  "allergens": [],
  "warnings": [],
  "recommendations": [],
  "limitations": "Information that could not be verified"
}}
"""

    response = client.models.generate_content(
        model=get_gemini_model(),
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.2
        )
    )

    response_text = (response.text or "").strip()

    if not response_text:
        raise RuntimeError("Gemini returned an empty response.")

    try:
        result = json.loads(response_text)
    except json.JSONDecodeError:
        raise RuntimeError("Gemini returned an invalid analysis format.")

    score = result.get("health_score", 0)

    try:
        score = max(0, min(100, int(score)))
    except (ValueError, TypeError):
        score = 0

    result["health_score"] = score

    if not isinstance(result.get("ingredients"), list):
        result["ingredients"] = []

    return result
