
ALTERNATIVES = {
    "chips": [
        "Roasted chickpeas",
        "Air-popped popcorn",
        "Roasted makhana"
    ],
    "soft drink": [
        "Plain water",
        "Unsweetened lemon water",
        "Coconut water"
    ],
    "chocolate": [
        "Fresh fruit",
        "Unsweetened cocoa snack",
        "Small portion of dark chocolate"
    ],
    "biscuits": [
        "Oats-based homemade snacks",
        "Roasted nuts (if safe for your allergies)",
        "Fresh fruit"
    ],
    "instant noodles": [
        "Vegetable-based homemade noodles",
        "Whole-wheat noodles",
        "Homemade vegetable soup"
    ]
}


def get_alternatives(food):
    food = food.lower().strip()

    for key, values in ALTERNATIVES.items():
        if key in food:
            return values

    return [
        "Fresh seasonal fruits",
        "Homemade meals with vegetables",
        "Whole-grain food options"
    ]
