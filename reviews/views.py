from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Review
from .forms import ReviewForm
from recipes.models import Recipe

from django.shortcuts import render, get_object_or_404
from recipes.models import Recipe

@login_required
def review_create_or_update(request, recipe_id):
    recipe = get_object_or_404(Recipe, id=recipe_id)

    review = Review.objects.filter(user=request.user, recipe=recipe).first()

    if request.method == "POST":
        form = ReviewForm(request.POST, instance=review)

        if form.is_valid():
            obj = form.save(commit=False)
            obj.user = request.user
            obj.recipe = recipe
            obj.save()

            return redirect(f"/recipes/{recipe_id}/")
    else:
        form = ReviewForm(instance=review)

    return render(request, "reviews/review_form.html", {
        "recipe": recipe,
        "form": form
    })
def category_list(request):
    categories = Category.objects.all().order_by("name")

    return render(request, "recipes/categories.html", {
        "categories": categories
    })



def recipes_by_category(request, category_id):
    category = get_object_or_404(Category, id=category_id)

    recipes = Recipe.objects.filter(
        categories=category
    ).distinct()

    return render(request, "recipes/recipes_by_category.html", {
        "category": category,
        "recipes": recipes
    })

