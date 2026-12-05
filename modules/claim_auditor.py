
import re

from modules.nutrition_engine import safe_number

SUGAR_INGREDIENTS = [
    "sugar",
    "glucose syrup",
    "corn syrup",
    "fructose",
    "dextrose",
    "honey",
    "jaggery",
    "molasses",
    "invert syrup"
]

PRESERVATIVE_TERMS = [
    "preservative",
    "sodium benzoate",
    "potassium sorbate",
    "calcium propionate",
    "sulphur dioxide",
    "sulfur dioxide",
    "sorbic acid"
]


def normalize_text(value):
    return re.sub(
        r"\s+",
        " ",
        str(value).lower()
    ).strip()


def audit_claims(
    marketing_claims,
    ingredients,
    nutrition_facts
):

    results = []

    ingredient_text = normalize_text(
        " ".join(ingredients or [])
    )

    nutrition_facts = nutrition_facts or {}

    for claim in marketing_claims or []:

        claim_text = normalize_text(claim)

        status = "Insufficient evidence"

        explanation = (
            "Available label information is not sufficient "
            "to verify this claim."
        )

        evidence = []

        if "no added sugar" in claim_text:

            matched = [
                item for item in SUGAR_INGREDIENTS
                if item in ingredient_text
            ]

            if matched:
                status = "Potential mismatch"
                evidence = [
                    "Sugar-related ingredients found: "
                    + ", ".join(matched)
                ]
                explanation = (
                    "Sugar-related ingredients appear in the "
                    "ingredient list. Further review against "
                    "applicable food-label regulations is required."
                )
            else:
                evidence = [
                    "No listed sugar-related ingredient detected."
                ]
                explanation = (
                    "This alone cannot establish that the "
                    "claim is valid."
                )

        elif "no preservative" in claim_text:

            matched = [
                item for item in PRESERVATIVE_TERMS
                if item in ingredient_text
            ]

            if matched:
                status = "Potential mismatch"
                evidence = [
                    "Possible preservative terms found: "
                    + ", ".join(matched)
                ]
                explanation = (
                    "A possible preservative term was detected. "
                    "Verify its identity and applicable rules."
                )
            else:
                evidence = [
                    "No known preservative keyword detected."
                ]
                explanation = (
                    "The ingredient list alone cannot confirm "
                    "a no-preservatives claim."
                )

        elif "high protein" in claim_text:

            protein = safe_number(
                nutrition_facts.get("protein")
            )

            if protein is not None:
                evidence = [
                    f"Extracted protein value: {protein}"
                ]
                explanation = (
                    "Protein information is available. "
                    "The applicable official threshold and "
                    "measurement basis must be checked."
                )
            else:
                evidence = ["Protein value is unavailable."]

        elif "low fat" in claim_text:

            fat = safe_number(
                nutrition_facts.get("total_fat")
            )

            if fat is not None:
                evidence = [
                    f"Extracted total fat value: {fat}"
                ]
                explanation = (
                    "Total fat information is available. "
                    "The official claim threshold must be checked."
                )
            else:
                evidence = ["Total fat value is unavailable."]

        elif "gluten free" in claim_text:

            evidence = [
                "The extracted ingredient list is not enough "
                "to confirm gluten-free status."
            ]

            explanation = (
                "Cross-contamination and applicable regulatory "
                "requirements must also be considered."
            )

        elif "no artificial flavors" in claim_text:

            evidence = [
                "No artificial flavor term was identified "
                "in the extracted ingredient information."
            ]

            explanation = (
                "The available ingredient information alone "
                "cannot conclusively verify this claim."
            )

        else:

            evidence = [
                "Claim: " + str(claim)
            ]

            explanation = (
                "Additional evidence and applicable official "
                "rules are needed to verify this claim."
            )

        results.append({
            "claim": claim,
            "status": status,
            "explanation": explanation,
            "evidence": evidence
        })

    return results
