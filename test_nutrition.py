
from modules.nutrition_engine import analyze_nutrition

sample_nutrition = {
    "total_sugar": "12 g",
    "protein": "8 g",
    "sodium": "350 mg",
    "total_fat": "10 g",
    "dietary_fiber": "4 g"
}

result = analyze_nutrition(sample_nutrition)

print("Nutrition Analysis:")
print(result)

print("\nInsights:")

for insight in result["insights"]:
    print("-", insight)
