import requests
from django.conf import settings

API_KEY = settings.USDA_API_KEY


def fetch_nutrition(product_name):
    try:
        url = "https://api.nal.usda.gov/fdc/v1/foods/search"

        res = requests.get(url, params={
            "query": product_name,
            "api_key": API_KEY,
            "pageSize": 1
        }, timeout=5)

        if res.status_code != 200:
            print("USDA BAD STATUS:", res.status_code)
            return None

        data = res.json()

        foods = data.get("foods")
        if not foods:
            print("NO USDA RESULTS")
            return None

        nutrients = foods[0].get("foodNutrients", [])

        def get_val(name):
            for n in nutrients:
                if n.get("nutrientName") == name:
                    return n.get("value", 0)
            return 0

        return {
            "calories": get_val("Energy"),
            "protein": get_val("Protein"),
            "fat": get_val("Total lipid (fat)"),
            "carbs": get_val("Carbohydrate, by difference"),
        }

    except Exception as e:
        print("USDA ERROR:", e)
        return None