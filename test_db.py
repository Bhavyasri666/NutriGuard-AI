
from database.db import init_db, save_analysis, get_history

init_db()

sample_data = {
    "product_name": "Test Food Product",
    "brand": "Test Brand",
    "ingredients": ["Wheat", "Sugar", "Salt"],
    "nutrition_facts": {
        "protein": "10 g",
        "total_sugar": "5 g"
    },
    "marketing_claims": ["High Protein"],
    "serving_size": "100 g"
}

save_analysis(sample_data)

history = get_history()

print("Database working successfully!")
print("Total records:", len(history))
print(history)
