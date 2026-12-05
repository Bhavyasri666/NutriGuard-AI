
from modules.claim_auditor import audit_claims


claims = [
    "No Added Sugar",
    "High Protein",
    "No Preservatives",
    "100% Natural"
]

ingredients = [
    "Wheat flour",
    "Sugar",
    "Vegetable oil",
    "Salt",
    "Sodium benzoate"
]

nutrition_facts = {
    "total_sugar": "12 g",
    "protein": "8 g",
    "total_fat": "10 g",
    "sodium": "350 mg"
}


results = audit_claims(
    claims,
    ingredients,
    nutrition_facts
)


print("CLAIMTRACE AI RESULTS")

for item in results:

    print("\nClaim:", item["claim"])
    print("Status:", item["status"])
    print("Explanation:", item["explanation"])
    print("Evidence:", item["evidence"])
