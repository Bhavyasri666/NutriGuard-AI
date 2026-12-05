
def health_recommendations(conditions, ingredients):
    conditions = conditions.lower()
    ingredients = ingredients.lower()

    recommendations = []

    if "diabetes" in conditions:
        if any(x in ingredients for x in
               ["sugar", "glucose", "corn syrup"]):
            recommendations.append(
                "Contains sugar-related ingredients. Check the "
                "nutrition label and serving size."
            )

    if "hypertension" in conditions or "high bp" in conditions:
        if "salt" in ingredients or "sodium" in ingredients:
            recommendations.append(
                "Check the sodium content per serving."
            )

    if "cholesterol" in conditions:
        if "hydrogenated oil" in ingredients:
            recommendations.append(
                "Check for trans fat and saturated fat."
            )

    if not recommendations:
        recommendations.append(
            "Review the nutrition facts and ingredient list "
            "before making a food choice."
        )

    return recommendations
