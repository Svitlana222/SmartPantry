from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from pantry.models import PantryItem
from recipes.models import Recipe, Ingredient, RecipeIngredient
from reviews.models import Review

User = get_user_model()


class Command(BaseCommand):
    help = "Seed database with AI test data"

    def handle(self, *args, **kwargs):

        anna, _ = User.objects.get_or_create(username="anna")
        anna.set_password("1234")
        anna.save()

        egg, _ = Ingredient.objects.get_or_create(name="Яйце")
        milk, _ = Ingredient.objects.get_or_create(name="Молоко")
        flour, _ = Ingredient.objects.get_or_create(name="Борошно")
        cheese, _ = Ingredient.objects.get_or_create(name="Сир чедер")

        omelet, _ = Recipe.objects.get_or_create(title="Омлет")
        RecipeIngredient.objects.get_or_create(recipe=omelet, ingredient=egg)
        RecipeIngredient.objects.get_or_create(recipe=omelet, ingredient=milk)
        RecipeIngredient.objects.get_or_create(recipe=omelet, ingredient=cheese)

        PantryItem.objects.get_or_create(user=anna, ingredient=egg)
        PantryItem.objects.get_or_create(user=anna, ingredient=milk)
        PantryItem.objects.get_or_create(user=anna, ingredient=flour)
        PantryItem.objects.get_or_create(user=anna, ingredient=cheese)

        Review.objects.get_or_create(user=anna, recipe=omelet, rating=5)

        self.stdout.write(self.style.SUCCESS("DATA CREATED"))