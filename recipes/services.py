from pantry.models import PantryItem
from recipes.models import Recipe
from reviews.models import Review
from django.db.models import Avg

def get_ai_recommendations(user):

    pantry_items = PantryItem.objects.filter(user=user).select_related("ingredient")


    user_ingredients = {
        item.ingredient_id: item.quantity for item in pantry_items
    }

    recommendations = []

    for recipe in Recipe.objects.all():

        recipe_items = recipe.recipe_ingredients.select_related("ingredient")

        if not recipe_items.exists():
            continue

        total_weight = 0
        matched_weight = 0

        have = []
        partial = []
        missing = []

        missing_penalty = 0

        for item in recipe_items:

            weight = getattr(item, "weight", 1)
            is_critical = getattr(item, "is_critical", False)

            total_weight += weight

            user_qty = user_ingredients.get(item.ingredient_id, 0)


            if user_qty >= item.quantity:
                have.append(item.ingredient.name)
                matched_weight += weight

            elif user_qty > 0:
                partial.append(item.ingredient.name)
                matched_weight += weight * 0.5
                missing_penalty += 0.3

            else:
                missing.append(item.ingredient.name)

                # критичні інгредієнти сильніше штрафують
                if is_critical:
                    missing_penalty += 1
                else:
                    missing_penalty += 0.5

        if total_weight == 0:
            continue

        match_score = matched_weight / total_weight


        avg_rating = (
            Review.objects.filter(recipe=recipe)
            .aggregate(avg=Avg("rating"))["avg"] or 0
        )

        rating_score = avg_rating / 5


        user_history_bonus = 0
        if Review.objects.filter(user=user, recipe=recipe).exists():
            user_history_bonus = 0.2


        ai_score = (
            (match_score * 0.6) +
            (rating_score * 0.3) +
            user_history_bonus -
            (missing_penalty * 0.05)
        )

        # 🎨 статус (для UI)
        if len(missing) == 0 and len(partial) == 0:
            status = "full"
        elif len(have) > 0:
            status = "partial"
        else:
            status = "none"

        recommendations.append({
            "recipe": recipe,
            "ai_score": round(ai_score, 3),
            "match_percent": round(match_score * 100, 1),

            "have": have,
            "partial": partial,
            "missing": missing,

            "status": status
        })

    recommendations.sort(key=lambda x: x["ai_score"], reverse=True)

    return recommendations


def get_explainable_recommendations(user):

    pantry_items = PantryItem.objects.filter(user=user).select_related("ingredient")

    user_ingredients = set(
        pantry_items.values_list("ingredient__name", flat=True)
    )

    recipes_data = []

    for recipe in Recipe.objects.all():

        recipe_items = recipe.recipe_ingredients.select_related("ingredient")

        have = []
        missing = []

        for item in recipe_items:
            if item.ingredient.name in user_ingredients:
                have.append(item.ingredient.name)
            else:
                missing.append(item.ingredient.name)

        if not recipe_items.exists():
            continue

        match_percent = round(
            (len(have) / recipe_items.count()) * 100,
            1
        )

        recipes_data.append({
            "recipe": recipe,
            "have": have,
            "missing": missing,
            "match_percent": match_percent
        })

    recipes_data.sort(key=lambda x: x["match_percent"], reverse=True)

    return {
        "user_ingredients": list(user_ingredients),
        "recipes": recipes_data
    }

def get_smart_recommendations(user):

    return get_ai_recommendations(user)