from django.db import models
from django.contrib.auth.models import User


class Category(models.Model):
    name = models.CharField(max_length=100)

    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="children"
    )

    is_global = models.BooleanField(default=True)

    owner = models.ForeignKey(
        User,
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="user_categories"
    )

    order = models.IntegerField(default=0)

    class Meta:
        ordering = ["order", "name"]

    def __str__(self):
        return self.name



class Recipe(models.Model):
    title = models.CharField(max_length=255)

    description = models.TextField(blank=True)
    instructions = models.TextField()

    image = models.ImageField(upload_to="recipes/", blank=True, null=True)

    categories = models.ManyToManyField(Category, related_name="recipes")

    servings = models.IntegerField(default=1)

    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="recipes_authored"
    )


    likes = models.ManyToManyField(
        User,
        related_name="liked_recipes",
        blank=True
    )

    saved_by = models.ManyToManyField(
        User,
        related_name="saved_recipes",
        blank=True
    )

    calories = models.FloatField(default=0)
    protein = models.FloatField(default=0)
    fat = models.FloatField(default=0)
    carbs = models.FloatField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title

    def likes_count(self):
        return self.likes.count()

    def saves_count(self):
        return self.saved_by.count()


    def calculate_nutrition(self):
        total_calories = 0
        total_protein = 0
        total_fat = 0
        total_carbs = 0

        for ri in self.recipe_ingredients.all():
            ing = ri.ingredient
            qty = ri.quantity


            if ing.unit == "kg":
                qty *= 1000
            elif ing.unit == "l":
                qty *= 1000
            elif ing.unit == "pcs":
                qty *= 100  # умовно 1 шт = 100г (можеш змінити)

            factor = qty / 100

            total_calories += ing.calories * factor
            total_protein += ing.protein * factor
            total_fat += ing.fat * factor
            total_carbs += ing.carbs * factor

        return {
            "calories": round(total_calories, 1),
            "protein": round(total_protein, 1),
            "fat": round(total_fat, 1),
            "carbs": round(total_carbs, 1),
        }


class Ingredient(models.Model):
    name = models.CharField(max_length=100)

    UNIT_CHOICES = [
        ("g", "Грами"),
        ("kg", "Кілограми"),
        ("ml", "Мілілітри"),
        ("l", "Літри"),
        ("pcs", "Штуки"),
    ]

    unit = models.CharField(max_length=10, choices=UNIT_CHOICES, default="g")

    calories = models.FloatField(default=0)
    protein = models.FloatField(default=0)
    fat = models.FloatField(default=0)
    carbs = models.FloatField(default=0)

    def __str__(self):
        return f"{self.name} ({self.unit})"



class RecipeIngredient(models.Model):
    recipe = models.ForeignKey(
        Recipe,
        on_delete=models.CASCADE,
        related_name="recipe_ingredients"
    )

    ingredient = models.ForeignKey(
        Ingredient,
        on_delete=models.CASCADE
    )

    quantity = models.FloatField()

    is_critical = models.BooleanField(default=False)
    weight = models.FloatField(default=1)

    def __str__(self):
        return f"{self.ingredient.name} - {self.quantity}"

    class Meta:
        unique_together = ("recipe", "ingredient")



class RecipeCollection(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="collections"
    )

    name = models.CharField(max_length=255)

    recipes = models.ManyToManyField(Recipe, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.user})"



class MealPlan(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="meal_plans"
    )

    date = models.DateField()

    MEAL_TYPES = [
        ("breakfast", "Сніданок"),
        ("lunch", "Обід"),
        ("dinner", "Вечеря"),
    ]

    meal_type = models.CharField(max_length=20, choices=MEAL_TYPES)

    recipe = models.ForeignKey(
        Recipe,
        on_delete=models.CASCADE
    )

    def __str__(self):
        return f"{self.user} - {self.date} - {self.meal_type}"



class CookingHistory(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="cooking_history"
    )

    recipe = models.ForeignKey(
        Recipe,
        on_delete=models.CASCADE
    )

    cooked_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user} cooked {self.recipe}"



class ShoppingList(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="shopping_lists"
    )

    name = models.CharField(max_length=255)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class ShoppingListItem(models.Model):
    shopping_list = models.ForeignKey(
        ShoppingList,
        on_delete=models.CASCADE,
        related_name="items"
    )

    ingredient = models.ForeignKey(
        Ingredient,
        on_delete=models.CASCADE
    )

    quantity = models.FloatField()

    is_bought = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.ingredient.name} - {self.quantity}"