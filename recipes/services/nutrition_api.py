import requests

def fetch_nutrition(product_name):
    url = "https://world.openfoodfacts.org/cgi/search.pl"

    params = {
        "search_terms": product_name,
        "search_simple": 1,
        "action": "process",
        "json": 1
    }

    try:
        res = requests.get(url, params=params, timeout=5)

        if res.status_code != 200:
            print("BAD STATUS:", res.status_code)
            return None

        try:
            data = res.json()
        except:
            print("NOT JSON RESPONSE")
            return None

        if not data.get("products"):
            print("NO PRODUCTS")
            return None

        nutriments = data["products"][0].get("nutriments", {})

        return {
            "calories": nutriments.get("energy-kcal_100g", 0),
            "protein": nutriments.get("proteins_100g", 0),
            "fat": nutriments.get("fat_100g", 0),
            "carbs": nutriments.get("carbohydrates_100g", 0),
        }

    except Exception as e:
        print("API ERROR:", e)
        return None