from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from .models import Ingredient
from social.models import Post, Comment
from social.models import Community
from django.db.models import Avg, Q
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .services.translator import translate_to_en
from django.core.paginator import Paginator
from .services.usda_api import fetch_nutrition
from .models import (
    Recipe, RecipeIngredient, Ingredient,
    Category, CookingHistory,
    ShoppingList, ShoppingListItem
)
from .forms import RecipeForm, RecipeIngredientForm
from pantry.models import PantryItem
from .services.recommendations import get_explainable_recommendations
from .recommender import get_hybrid_ai_recommendations


@login_required
def cook_recipe(request, recipe_id):
    recipe = get_object_or_404(Recipe, id=recipe_id)

    missing = []

    for ri in RecipeIngredient.objects.filter(recipe=recipe):
        item = PantryItem.objects.filter(
            user=request.user,
            ingredient=ri.ingredient
        ).first()

        if not item or item.quantity < ri.quantity:
            missing.append({
                "ingredient": ri.ingredient,
                "need": ri.quantity,
                "have": item.quantity if item else 0
            })


    if missing:

        shopping_list, _ = ShoppingList.objects.get_or_create(
            user=request.user,
            status="active",
            defaults={"name": "Авто список"}
        )

        for m in missing:
            qty = m["need"] - m["have"]

            if qty <= 0:
                continue

            item, created = ShoppingListItem.objects.get_or_create(
                shopping_list=shopping_list,
                ingredient=m["ingredient"],
                defaults={"quantity": qty}
            )

            if not created:
                item.quantity += qty
                item.save()

        return JsonResponse({
            "success": False,
            "missing": [m["ingredient"].name for m in missing]
        })


    for ri in RecipeIngredient.objects.filter(recipe=recipe):
        item = PantryItem.objects.get(
            user=request.user,
            ingredient=ri.ingredient
        )

        item.quantity -= ri.quantity

        if item.quantity <= 0:
            item.delete()
        else:
            item.save()

    return JsonResponse({"success": True})
@login_required
def cooked_recipes(request):
    recipes = Recipe.objects.filter(cookinghistory__user=request.user)

    return render(request, "recipes/cooked.html", {
        "recipes": recipes
    })




@login_required
def saved_recipes(request):
    recipes = request.user.saved_recipes.all()

    return render(request, "recipes/saved.html", {
        "recipes": recipes
    })


@login_required
@require_POST
def save_recipe(request, recipe_id):
    recipe = get_object_or_404(Recipe, id=recipe_id)
    recipe.saved_by.add(request.user)
    return JsonResponse({"success": True})

@login_required
@require_POST
def add_to_pantry_from_recipe(request, recipe_id):
    recipe = get_object_or_404(Recipe, id=recipe_id)

    added = 0

    for ri in RecipeIngredient.objects.filter(recipe=recipe):

        pantry_item = PantryItem.objects.filter(
            user=request.user,
            ingredient=ri.ingredient
        ).first()

        need = ri.quantity

        # 🔹 якщо НЕМАЄ — створюємо
        if not pantry_item:
            PantryItem.objects.create(
                user=request.user,
                ingredient=ri.ingredient,
                quantity=need,
                unit=ri.ingredient.unit
            )
            added += 1

        else:
            pantry_item.quantity += need
            pantry_item.save()
            added += 1

    return JsonResponse({
        "success": True,
        "added": added,
        "message": "updated" if added > 0 else "already_full"
    })

@login_required
def recipe_list(request):
    recipes = Recipe.objects.all()

    return render(request, "recipes/recipe_list.html", {
        "recipes": recipes
    })
@login_required
def recipe_detail(request, recipe_id):
    recipe = get_object_or_404(Recipe, id=recipe_id)

    posts = Post.objects.filter(recipe=recipe).select_related("author", "community")

    comments = Comment.objects.filter(post__recipe=recipe).select_related("user", "post")
    if request.method == "POST":
        form = RecipeIngredientForm(request.POST)
        if form.is_valid():
            ri = form.save(commit=False)
            ri.recipe = recipe
            ri.save()
            return redirect(f"/recipes/{recipe.id}/")
    else:
        form = RecipeIngredientForm()

    ingredients = RecipeIngredient.objects.filter(recipe=recipe)
    avg_rating = recipe.reviews.aggregate(avg=Avg("rating"))["avg"]

    shopping_lists = ShoppingList.objects.filter(user=request.user)

    pantry = {
        p.ingredient_id: p.quantity
        for p in PantryItem.objects.filter(user=request.user)
    }

    nutrition = recipe.calculate_nutrition()

    communities = Community.objects.all()

    return render(request, "recipes/recipe_detail.html", {
        "recipe": recipe,
        "ingredients": ingredients,
        "avg_rating": avg_rating,
        "form": form,
        "posts": posts,
        "comments": comments,
        "shopping_lists": shopping_lists,
        "nutrition": nutrition,
        "pantry": pantry,
        "communities": communities
    })
@login_required
def recipe_create(request):

    if request.method == "POST":
        form = RecipeForm(request.POST, request.FILES)

        if form.is_valid():

            recipe = form.save(commit=False)
            recipe.author = request.user

            recipe.save()

            # 🔥 ГОЛОВНИЙ ФІКС
            form.save_m2m()

            return redirect(
                "recipe_add_ingredients",
                recipe_id=recipe.id
            )

    else:
        form = RecipeForm()

    return render(request, "recipes/recipe_create.html", {
        "form": form
    })

@login_required
def manage_recipes(request):

    # 🔥 ВСІ РЕЦЕПТИ
    recipes = Recipe.objects.all().order_by("-id")

    return render(request, "recipes/manage_recipes.html", {
        "recipes": recipes
    })

@login_required
def recipe_add_ingredients(request, recipe_id):
    recipe = get_object_or_404(Recipe, id=recipe_id)

    if request.method == "POST":
        form = RecipeIngredientForm(request.POST)
        if form.is_valid():
            ri = form.save(commit=False)
            ri.recipe = recipe
            ri.save()
            return redirect("recipe_add_ingredients", recipe_id=recipe.id)
    else:
        form = RecipeIngredientForm()

    items = recipe.recipe_ingredients.select_related("ingredient")

    pantry = {
        p.ingredient_id: p.quantity
        for p in PantryItem.objects.filter(user=request.user)
    }

    shopping_lists = ShoppingList.objects.filter(user=request.user)
    nutrition = recipe.calculate_nutrition()
    return render(request, "recipes/recipe_detail.html", {
        "recipe": recipe,
        "ingredients": items,
        "edit_mode": True,
        "form": form,
        "pantry": pantry,
        "nutrition": nutrition,
        "shopping_lists": shopping_lists  # щоб не ламався select
    })

@login_required
def recipe_table_api(request):
    query = request.GET.get("q", "")
    page = int(request.GET.get("page", 1))

    recipes = Recipe.objects.order_by("-id")

    if query:
        recipes = recipes.filter(title__icontains=query)

    paginator = Paginator(recipes, 10)
    page_obj = paginator.get_page(page)

    data = []
    for r in page_obj:
        data.append({
            "id": r.id,
            "title": r.title,
            "instructions": r.instructions or "",
            "categories": [c.name for c in r.categories.all()],
            "servings": r.servings,
            "created": r.created_at.strftime("%Y-%m-%d"),
        })

    return JsonResponse({
        "recipes": data,
        "page": page_obj.number,
        "total_pages": paginator.num_pages,
    })


@login_required
@require_POST
def recipe_create_api(request):
    title = request.POST.get("title")

    if not title:
        return JsonResponse({"success": False})

    Recipe.objects.create(
        title=title,
        author=request.user
    )

    return JsonResponse({"success": True})


@login_required
@require_POST
def recipe_update_api(request, recipe_id):
    recipe = get_object_or_404(Recipe, id=recipe_id)

    recipe.title = request.POST.get("title")
    recipe.instructions = request.POST.get("instructions", "")
    recipe.save()

    return JsonResponse({"success": True})


@login_required
@require_POST
def recipe_delete_api(request, recipe_id):
    recipe = get_object_or_404(Recipe, id=recipe_id)
    recipe.delete()

    return JsonResponse({"success": True})



@login_required
def recipe_ingredients_api(request, recipe_id):
    recipe = get_object_or_404(Recipe, id=recipe_id)

    data = []
    for ri in recipe.recipe_ingredients.all():
        data.append({
            "id": ri.id,
            "name": ri.ingredient.name,
            "quantity": ri.quantity,
        })

    return JsonResponse({"ingredients": data})


@login_required
@require_POST
def recipe_add_ingredient_api(request, recipe_id):
    recipe = get_object_or_404(Recipe, id=recipe_id)

    name = request.POST.get("name", "").strip()
    quantity = request.POST.get("quantity", "1")
    unit = request.POST.get("unit", "g")
    if not name:
        return JsonResponse({"success": False, "error": "empty name"})

    try:
        quantity = float(quantity)
    except ValueError:
        quantity = 1

    print("ADD INGREDIENT START:", name, quantity)

    ingredient = Ingredient.objects.filter(name__iexact=name).first()

    if not ingredient:
        ingredient = Ingredient.objects.create(
            name=name,
            unit=unit
        )

    if ingredient.calories == 0:
        translated = translate_to_en(name)
        print("TRANSLATED:", translated)

        nutrition = fetch_nutrition(translated)
        print("API:", nutrition)
        if not nutrition:
            print("FALLBACK USED")

            nutrition = {
                "calories": 50,
                "protein": 1,
                "fat": 1,
                "carbs": 10,
            }

        if nutrition:
            ingredient.calories = nutrition.get("calories", 0) or 0
            ingredient.protein = nutrition.get("protein", 0) or 0
            ingredient.fat = nutrition.get("fat", 0) or 0
            ingredient.carbs = nutrition.get("carbs", 0) or 0
            ingredient.save()

    RecipeIngredient.objects.update_or_create(
        recipe=recipe,
        ingredient=ingredient,
        defaults={"quantity": quantity}
    )

    return JsonResponse({"success": True})

@login_required
@require_POST
def recipe_delete_ingredient_api(request, ri_id):
    ri = get_object_or_404(RecipeIngredient, id=ri_id)
    ri.delete()
    return JsonResponse({"success": True})


# ==========================================================
# 🔹 КАТЕГОРІЇ
# ==========================================================

def category_list(request):
    categories = Category.objects.all().order_by("name")

    return render(request, "recipes/categories.html", {
        "categories": categories
    })


def recipes_by_category(request, category_id):
    category = get_object_or_404(Category, id=category_id)

    recipes = Recipe.objects.filter(categories=category)

    return render(request, "recipes/recipes_by_category.html", {
        "category": category,
        "recipes": recipes
    })


# ==========================================================
# 🔹 РЕКОМЕНДАЦІЇ
# ==========================================================

@login_required
def ai_recommendations(request):
    data = get_explainable_recommendations(request.user)
    return render(request, "recipes/ai.html", data)


@login_required
def smart_recipes(request):
    recommendations = get_hybrid_ai_recommendations(request.user)

    for rec in recommendations:
        if rec["match_percent"] == 100:
            rec["status"] = "full"
        elif rec["match_percent"] > 0:
            rec["status"] = "partial"
        else:
            rec["status"] = "none"

    return render(request, "recipes/smart.html", {
        "recommendations": recommendations
    })


@login_required
def smart_recommendations_view(request):
    return smart_recipes(request)



@login_required
def shopping_lists_api(request):
    lists = ShoppingList.objects.filter(user=request.user)

    data = [{"id": l.id, "name": l.name} for l in lists]

    return JsonResponse({"lists": data})


@login_required
@require_POST
def shopping_list_create(request):
    name = request.POST.get("name")

    l = ShoppingList.objects.create(
        user=request.user,
        name=name
    )

    return JsonResponse({"success": True})


@login_required
@require_POST
def add_recipe_to_shopping_list(request, recipe_id):
    list_id = request.POST.get("list_id")

    shopping_list = ShoppingList.objects.get(id=list_id)
    recipe = get_object_or_404(Recipe, id=recipe_id)

    for ri in RecipeIngredient.objects.filter(recipe=recipe):
        item, created = ShoppingListItem.objects.get_or_create(
            shopping_list=shopping_list,
            ingredient=ri.ingredient,
            defaults={"quantity": ri.quantity}
        )

        if not created:
            item.quantity += ri.quantity
            item.save()

    return JsonResponse({"success": True})

@login_required
def shopping_lists(request):
    lists = ShoppingList.objects.filter(user=request.user)

    return render(request, "recipes/shopping_lists.html", {
        "lists": lists
    })


@login_required
@require_POST
def create_shopping_list(request):
    name = request.POST.get("name")

    if name:
        ShoppingList.objects.create(
            user=request.user,
            name=name
        )

    return JsonResponse({"success": True})


@login_required
@require_POST
def add_recipe_to_list(request, recipe_id):
    list_id = request.POST.get("list_id")

    shopping_list = ShoppingList.objects.get(id=list_id, user=request.user)

    ingredients = RecipeIngredient.objects.filter(recipe_id=recipe_id)

    for ri in ingredients:
        ShoppingListItem.objects.create(
            shopping_list=shopping_list,
            ingredient=ri.ingredient,
            quantity=ri.quantity
        )

    return JsonResponse({"success": True})


@login_required
@require_POST
def toggle_item(request, item_id):
    item = ShoppingListItem.objects.get(id=item_id, shopping_list__user=request.user)

    item.is_bought = not item.is_bought
    item.save()

    return JsonResponse({
        "success": True,
        "is_bought": item.is_bought
    })

@login_required
@require_POST
def delete_shopping_list(request, list_id):
    ShoppingList.objects.filter(id=list_id, user=request.user).delete()
    return JsonResponse({"success": True})


@login_required
@require_POST
def finish_shopping_list(request, list_id):
    sl = ShoppingList.objects.get(id=list_id, user=request.user)
    sl.status = "done"
    sl.save()

    return JsonResponse({"success": True})


@login_required
@require_POST
def add_missing_to_list(request, recipe_id):
    list_id = request.POST.get("list_id")

    shopping_list = ShoppingList.objects.get(
        id=list_id,
        user=request.user
    )

    recipe_items = RecipeIngredient.objects.filter(recipe_id=recipe_id)

    for ri in recipe_items:
        pantry_item = PantryItem.objects.filter(
            user=request.user,
            ingredient=ri.ingredient
        ).first()


        if not pantry_item or pantry_item.quantity < ri.quantity:
            missing_qty = ri.quantity

            if pantry_item:
                missing_qty = ri.quantity - pantry_item.quantity

            if missing_qty <= 0:
                continue


            item, created = ShoppingListItem.objects.get_or_create(
                shopping_list=shopping_list,
                ingredient=ri.ingredient,
                defaults={"quantity": missing_qty}
            )

            if not created:
                item.quantity += missing_qty
                item.save()

    return JsonResponse({"success": True})
@login_required
def add_from_pantry_to_recipe(request, recipe_id):
    recipe = get_object_or_404(Recipe, id=recipe_id)

    ingredients = RecipeIngredient.objects.filter(recipe=recipe)

    for ri in ingredients:
        item, created = PantryItem.objects.get_or_create(
            user=request.user,
            ingredient=ri.ingredient,
            defaults={
                "quantity": ri.quantity,
                "unit": ri.ingredient.unit
            }
        )

        if not created:
            item.quantity += ri.quantity
            item.save()

    return redirect(f"/recipes/{recipe.id}/")
from social.models import Post

@login_required
def add_recipe_from_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)


    if not hasattr(post, "recipe") or not post.recipe:
        return redirect("/social/")

    recipe = post.recipe

    recipe.saved_by.add(request.user)

    return redirect(f"/recipes/{recipe.id}/")

@login_required
def ingredient_search_api(request):
    q = request.GET.get("q", "")

    ingredients = Ingredient.objects.filter(
        name__icontains=q
    )[:10]

    data = [{"id": i.id, "name": i.name} for i in ingredients]

    return JsonResponse({"results": data})

@login_required
@require_POST
def add_missing_to_pantry(request, recipe_id):
    recipe = get_object_or_404(Recipe, id=recipe_id)

    for ri in RecipeIngredient.objects.filter(recipe=recipe):
        pantry_item = PantryItem.objects.filter(
            user=request.user,
            ingredient=ri.ingredient
        ).first()

        need = ri.quantity

        if not pantry_item:
            PantryItem.objects.create(
                user=request.user,
                ingredient=ri.ingredient,
                quantity=need,
                unit=ri.ingredient.unit
            )
        else:
            if pantry_item.quantity < need:
                pantry_item.quantity = need
                pantry_item.save()

    return JsonResponse({"success": True})

