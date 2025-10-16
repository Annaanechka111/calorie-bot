import requests
def get_nutrition(product_name):
    url = f"https://www.tablycjakalorijnosti.com.ua/autocomplete/foodstuff-activity-meal?query=%D0%B1%D0%B0%D0%BD%D0%B0%D0%BD&format=json"
    response = requests.get(url)
    data = response.json()
    print(data)
    
    product = data[0]
    nutriments = product.get("value")
   
    return {
        "value": nutriments,
    }
result = get_nutrition("banana")
print(result)