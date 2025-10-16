import requests
def get_nutrition(product_name):
    url = f"https://world.openfoodfacts.org/cgi/search.pl?search_terms={product_name}&search_simple=1&json=1&page_size=1"
    response = requests.get(url)
    data = response.json()
    print(data)
    if data["count"] == 0:
        return None

    product = data["products"][0]
    nutriments = product.get("nutriments", {})
    calories = nutriments.get("energy-kcal_100g")
    protein = nutriments.get("proteins_100g")
    fat = nutriments.get("fat_100g")
    carbs = nutriments.get("carbohydrates_100g")

    return {
        "calories": calories,
        "protein": protein,
        "fat": fat,
        "carbs": carbs
    }
result = get_nutrition("banana")
print(result)