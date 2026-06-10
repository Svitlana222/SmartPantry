from __future__ import annotations

import numpy as np
from django.db.models import Count, Avg
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.decomposition import TruncatedSVD
from scipy import sparse

from pantry.models import PantryItem
from recipes.models import Recipe
from reviews.models import Review


def _recipe_ingredient_docs():
    recipes = list(
        Recipe.objects.all().prefetch_related("recipe_ingredients__ingredient")
    )

    recipe_ids = []
    docs = []

    for recipe in recipes:
        items = list(recipe.recipe_ingredients.all())

        if not items:
            recipe_ids.append(recipe.id)
            docs.append("")
            continue

        names = [
            ri.ingredient.name.lower().strip()
            for ri in items
            if ri.ingredient and ri.ingredient.name
        ]

        recipe_ids.append(recipe.id)
        docs.append(" ".join(names))

    return recipes, recipe_ids, docs


def _build_content_model():
    recipes, recipe_ids, docs = _recipe_ingredient_docs()

    if not recipe_ids:
        return [], [], None, None

    if all(not doc for doc in docs):
        return recipes, recipe_ids, None, None

    vectorizer = TfidfVectorizer(
        token_pattern=r"(?u)\b\w+\b",
        lowercase=True
    )

    recipe_vectors = vectorizer.fit_transform(docs)

    return recipes, recipe_ids, vectorizer, recipe_vectors


def _build_cf_model(recipe_ids):
    qs = Review.objects.filter(
        recipe_id__in=recipe_ids
    ).values_list("user_id", "recipe_id", "rating")

    rows = []
    cols = []
    data = []

    user_map = {}
    recipe_map = {rid: i for i, rid in enumerate(recipe_ids)}

    for user_id, recipe_id, rating in qs:
        if user_id not in user_map:
            user_map[user_id] = len(user_map)

        row_index = user_map[user_id]
        col_index = recipe_map.get(recipe_id)

        if col_index is None:
            continue

        value = float(rating) if rating is not None else 1.0

        rows.append(row_index)
        cols.append(col_index)
        data.append(value)

    if not data:
        return None, None, user_map, recipe_map

    matrix = sparse.csr_matrix(
        (data, (rows, cols)),
        shape=(len(user_map), len(recipe_ids))
    )

    n_components = min(32, matrix.shape[0] - 1, matrix.shape[1] - 1)

    if n_components < 2:
        return None, None, user_map, recipe_map

    svd = TruncatedSVD(n_components=n_components, random_state=42)

    user_factors = svd.fit_transform(matrix)
    recipe_factors = svd.components_.T

    return user_factors, recipe_factors, user_map, recipe_map


def _normalize_scores(scores: np.ndarray) -> np.ndarray:
    if scores is None or len(scores) == 0:
        return np.array([])

    scores = np.asarray(scores, dtype=float)

    if scores.max() > scores.min():
        return (scores - scores.min()) / (scores.max() - scores.min())

    return np.zeros(len(scores))

def get_hybrid_ai_recommendations(user, top_n=20):
    recipes, recipe_ids, vectorizer, recipe_vectors = _build_content_model()

    if not recipe_ids:
        return []

    pantry_items = list(
        PantryItem.objects.filter(user=user).select_related("ingredient")
    )

    user_ingredient_quantities = {
        item.ingredient_id: float(item.quantity)
        for item in pantry_items
    }

    user_ingredient_names = [
        item.ingredient.name
        for item in pantry_items
        if item.ingredient
    ]


    if recipe_vectors is not None:
        liked_ids = list(
            Review.objects.filter(user=user, rating__gte=4)
            .values_list("recipe_id", flat=True)
        )

        if liked_ids:
            liked_cols = [
                recipe_ids.index(rid)
                for rid in liked_ids
                if rid in recipe_ids
            ]

            if liked_cols:
                user_profile = np.asarray(recipe_vectors[liked_cols].mean(axis=0))
                content_scores = cosine_similarity(
                    user_profile,
                    recipe_vectors
                ).ravel()
            else:
                content_scores = np.zeros(len(recipe_ids))
        else:
            content_scores = np.zeros(len(recipe_ids))
    else:
        content_scores = np.zeros(len(recipe_ids))

    content_scores = _normalize_scores(content_scores)


    user_factors, recipe_factors, user_map, recipe_map = _build_cf_model(recipe_ids)

    if user_factors is not None and user.id in user_map:
        user_vector = user_factors[user_map[user.id]]
        cf_scores = np.asarray(recipe_factors @ user_vector)
        cf_scores = _normalize_scores(cf_scores)
    else:
        cf_scores = np.zeros(len(recipe_ids))


    pantry_scores = np.zeros(len(recipe_ids))
    have_lists = []
    partial_lists = []
    missing_lists = []
    statuses = []

    recipe_by_id = {r.id: r for r in recipes}

    for i, rid in enumerate(recipe_ids):
        recipe = recipe_by_id[rid]
        items = list(recipe.recipe_ingredients.all())

        if not items:
            pantry_scores[i] = 0
            statuses.append("none")
            have_lists.append([])
            partial_lists.append([])
            missing_lists.append([])
            continue

        have, partial, missing = [], [], []
        matched = 0

        for ri in items:
            user_q = user_ingredient_quantities.get(ri.ingredient_id, 0)
            needed = float(ri.quantity) * (recipe.servings or 1)

            if user_q >= needed:
                have.append(ri.ingredient.name)
                matched += 1
            elif user_q > 0:
                partial.append(ri.ingredient.name)
                matched += 0.5
            else:
                missing.append(ri.ingredient.name)

        pantry_scores[i] = matched / len(items)

        if not missing and not partial:
            statuses.append("full")
        elif have or partial:
            statuses.append("partial")
        else:
            statuses.append("none")

        have_lists.append(have)
        partial_lists.append(partial)
        missing_lists.append(missing)


    final_scores = (
        0.45 * content_scores +
        0.35 * cf_scores +
        0.20 * pantry_scores
    )

    indices = list(range(len(recipe_ids)))
    indices.sort(key=lambda i: final_scores[i], reverse=True)
    indices = indices[:top_n]

    status_colors = {
        "full": "green",
        "partial": "yellow",
        "none": "red"
    }

    results = []

    for i in indices:
        recipe = recipe_by_id[recipe_ids[i]]

        results.append({
            "recipe": recipe,
            "match_percent": round(pantry_scores[i] * 100, 1),
            "status": statuses[i],
            "color": status_colors[statuses[i]],
            "can_cook": statuses[i] == "full",
            "have": have_lists[i],
            "partial": partial_lists[i],
            "missing": missing_lists[i],
            "need_to_buy": missing_lists[i],
            "have_count": len(have_lists[i]),
            "missing_count": len(missing_lists[i]) + len(partial_lists[i]),
        })

    return results