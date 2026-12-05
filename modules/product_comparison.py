
def compare_products(product1, product2):
    """
    Compare nutrition facts of two food products.
    Returns factual differences without declaring either product healthier.
    """

    nutrition_fields = [
        "calories",
        "total_fat",
        "saturated_fat",
        "total_sugar",
        "added_sugar",
        "protein",
        "sodium",
        "dietary_fiber"
    ]

    facts1 = product1.get("nutrition_facts", {})
    facts2 = product2.get("nutrition_facts", {})

    results = []

    for field in nutrition_fields:
        value1 = facts1.get(field)
        value2 = facts2.get(field)

        if value1 is None or value2 is None:
            results.append({
                "nutrient": field.replace("_", " ").title(),
                "product1": value1,
                "product2": value2,
                "difference": None,
                "status": "Insufficient data"
            })
            continue

        try:
            num1 = float(str(value1).lower().replace(",", "").replace("mg", "").replace("g", "").replace("kcal", "").strip())
            num2 = float(str(value2).lower().replace(",", "").replace("mg", "").replace("g", "").replace("kcal", "").strip())

            difference = round(num1 - num2, 2)

            results.append({
                "nutrient": field.replace("_", " ").title(),
                "product1": value1,
                "product2": value2,
                "difference": difference,
                "status": "Equal" if difference == 0 else (
                    "Product 1 Higher" if difference > 0 else "Product 2 Higher"
                )
            })

        except (ValueError, TypeError):
            results.append({
                "nutrient": field.replace("_", " ").title(),
                "product1": value1,
                "product2": value2,
                "difference": None,
                "status": "Invalid data"
            })

    return results
