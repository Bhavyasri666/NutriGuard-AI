
def safe_number(value):
    """
    Convert nutrition text into a numeric value.
    Example: '12 g' -> 12.0
    """
    if value is None:
        return None

    try:
        text = str(value).lower().replace(",", "").strip()

        for unit in ["mg", "mcg", "kcal", "cal", "g"]:
            text = text.replace(unit, "")

        text = text.strip()

        return float(text)

    except (ValueError, TypeError):
        return None


def analyze_nutrition(nutrition_facts):

    if not nutrition_facts:
        return {
            "values": {},
            "insights": [
                "Nutrition information is unavailable."
            ]
        }

    insights = []
    values = {}

    for key, value in nutrition_facts.items():
        values[key] = safe_number(value)

    sugar = values.get("total_sugar")
    protein = values.get("protein")
    sodium = values.get("sodium")
    fat = values.get("total_fat")
    fiber = values.get("dietary_fiber")

    # Sugar insights
    if sugar is not None:

        if sugar >= 15:
            insights.append(
                "Sugar value is relatively high per the provided quantity. "
                "Check the serving size before interpreting it."
            )

        elif sugar <= 5:
            insights.append(
                "Sugar value is relatively low per the provided quantity."
            )

        else:
            insights.append(
                "Sugar is present in a moderate amount per the provided quantity."
            )

    # Protein insights
    if protein is not None:

        if protein >= 10:
            insights.append(
                "This product provides a notable amount of protein "
                "per the provided quantity."
            )

        else:
            insights.append(
                "Protein content is relatively low per the provided quantity."
            )

    # Sodium insights
    if sodium is not None:

        if sodium >= 400:
            insights.append(
                "Sodium value is relatively high per the provided quantity."
            )

        else:
            insights.append(
                "Sodium value is below 400 mg per the provided quantity."
            )

    # Fat insights
    if fat is not None:

        if fat >= 15:
            insights.append(
                "Total fat is relatively high per the provided quantity."
            )

        else:
            insights.append(
                "Total fat is below 15 g per the provided quantity."
            )

    # Fiber insights
    if fiber is not None:

        if fiber >= 5:
            insights.append(
                "This product contains a notable amount of dietary fiber."
            )

        else:
            insights.append(
                "Dietary fiber content is relatively low per the provided quantity."
            )

    if not insights:
        insights.append(
            "Insufficient nutrition information for analysis."
        )

    return {
        "values": values,
        "insights": insights
    }


def calculate_serving_total(value, servings):

    number = safe_number(value)

    if number is None or servings <= 0:
        return None

    return round(number * servings, 2)
