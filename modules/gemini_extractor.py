
import os
import json
import re
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

MODEL_NAME = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
)

FALLBACK_MODEL = os.getenv(
    "GEMINI_FALLBACK_MODEL",
    "gemini-3.8-flash"
)


def empty_result():
    return {
        "product_name": "Not detected",
        "brand": "Not detected",
        "serving_size": "Not detected",
        "ingredients": [],
        "nutrition_facts": {
            "calories": None,
            "total_fat": None,
            "saturated_fat": None,
            "trans_fat": None,
            "cholesterol": None,
            "sodium": None,
            "total_carbohydrate": None,
            "dietary_fiber": None,
            "total_sugar": None,
            "added_sugar": None,
            "protein": None,
            "potassium": None
        },
        "marketing_claims": [],
        "unclear_fields": [],
        "notes": [],
        "raw_ocr_text": ""
    }


def get_client():
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY not found in .env file."
        )

    return genai.Client(api_key=api_key)


PROMPT = """
You are NutriGuard AI, a food label analysis assistant.

Analyze the uploaded food package image carefully.

Return valid JSON with these keys:

{
  "product_name": "",
  "brand": "",
  "serving_size": "",
  "ingredients": [],
  "nutrition_facts": {
    "calories": null,
    "total_fat": null,
    "saturated_fat": null,
    "trans_fat": null,
    "cholesterol": null,
    "sodium": null,
    "total_carbohydrate": null,
    "dietary_fiber": null,
    "total_sugar": null,
    "added_sugar": null,
    "protein": null,
    "potassium": null
  },
  "marketing_claims": [],
  "unclear_fields": [],
  "notes": [],
  "raw_ocr_text": ""
}

IMPORTANT RULES:

1. Product name should include brand and product type
   when both are visible.
   Example: Lay's Potato Chips.

2. Extract the complete ingredient list.

3. Preserve nutrition values and units exactly.

4. Never confuse nutrient quantity with % Daily Value.

5. If the label says:
   "Not a significant source of added sugars"
   set added_sugar to exactly that statement.

6. Do not guess missing values.

7. Extract actual marketing claims such as:
   No preservatives, Gluten Free, No artificial flavors,
   No added sugar.

8. Do not classify ordinary product descriptions,
   such as "farm-grown potatoes", as marketing claims.

9. Do not classify slogans, contact information,
   freshness dates or advertising sentences as claims.

10. Put unreadable fields in unclear_fields.

11. Include warnings for blurry or incomplete images.

12. Return JSON only. No Markdown.
"""


def call_gemini(client, model, image_bytes, mime_type):

    image_part = types.Part.from_bytes(
        data=image_bytes,
        mime_type=mime_type
    )

    response = client.models.generate_content(
        model=model,
        contents=[PROMPT, image_part],
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.1
        )
    )

    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    text = response.text.strip()

    text = re.sub(
        r"^```(?:json)?\s*|\s*```$",
        "",
        text
    )

    return json.loads(text)


def is_temporary_error(error):
    message = str(error).upper()

    return (
        "503" in message
        or "UNAVAILABLE" in message
        or "HIGH DEMAND" in message
    )


def prepare_result(result):

    default = empty_result()

    if not isinstance(result, dict):
        raise ValueError("Invalid JSON response from Gemini.")

    for key, value in default.items():
        result.setdefault(key, value)

    if not isinstance(result["nutrition_facts"], dict):
        result["nutrition_facts"] = {}

    for key, value in default["nutrition_facts"].items():
        result["nutrition_facts"].setdefault(key, value)

    for key in [
        "ingredients",
        "marketing_claims",
        "unclear_fields",
        "notes"
    ]:
        if not isinstance(result[key], list):
            result[key] = []

    # Correct product name when brand and product type are known
    brand = str(result.get("brand") or "").strip()
    product = str(result.get("product_name") or "").strip()

    if (
        brand
        and product
        and product.lower() != "not detected"
        and brand.lower() not in product.lower()
    ):
        result["product_name"] = brand + " " + product

    # Recover the added-sugar statement if Gemini placed it
    # in raw text or notes instead of the nutrition field.
    combined_text = json.dumps(result).lower()

    added_sugar_phrases = [
        "not a significant source of added sugars",
        "not a significant source of added sugar"
    ]

    for phrase in added_sugar_phrases:
        if phrase in combined_text:
            current = result["nutrition_facts"].get("added_sugar")

            if current is None or str(current).lower() in [
                "not detected",
                "unknown",
                ""
            ]:
                result["nutrition_facts"]["added_sugar"] = (
                    "Not a significant source of added sugars"
                )
            break

    # Remove ordinary product descriptions from marketing claims
    excluded_phrases = [
        "farm-grown potatoes",
        "farm grown potatoes"
    ]

    cleaned_claims = []

    for claim in result["marketing_claims"]:
        claim_text = str(claim).strip().lower()

        if not any(
            phrase in claim_text
            for phrase in excluded_phrases
        ):
            cleaned_claims.append(str(claim).strip())

    result["marketing_claims"] = cleaned_claims

    return result


def extract_food_label(image_bytes, mime_type=None):

    if not image_bytes:
        return None, "Please upload a food label image."

    if mime_type not in [
        "image/jpeg",
        "image/png",
        "image/webp"
    ]:
        return None, "Please upload a JPG, PNG or WEBP image."

    try:
        client = get_client()

        models = [MODEL_NAME]

        if FALLBACK_MODEL != MODEL_NAME:
            models.append(FALLBACK_MODEL)

        last_error = None

        for model in models:

            for wait_time in [2, 5]:

                try:
                    result = call_gemini(
                        client,
                        model,
                        image_bytes,
                        mime_type
                    )

                    result = prepare_result(result)

                    result["notes"].append(
                        "Analysis generated using " + model
                    )

                    return result, None

                except Exception as error:

                    last_error = error

                    if not is_temporary_error(error):
                        break

                    time.sleep(wait_time)

        if last_error:
            if is_temporary_error(last_error):
                return None, (
                    "Gemini is temporarily unavailable. "
                    "Please try again after a few minutes."
                )

            return None, "Food label analysis failed: " + str(last_error)

        return None, "Unable to analyze this image."

    except Exception as error:
        return None, "Food label analysis failed: " + str(error)
