from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from recipes.models import Recipe, Ingredient, RecipeIngredient, Category


class Command(BaseCommand):
    help = "FULL REAL SEED WITH CATEGORIES"

    def handle(self, *args, **kwargs):

        User.objects.filter(username="admin").delete()

        user = User.objects.create_user(
            username="admin",
            password="1234"
        )


        RecipeIngredient.objects.all().delete()
        Recipe.objects.all().delete()
        Ingredient.objects.all().delete()
        Category.objects.all().delete()

        breakfast = Category.objects.create(name="Сніданки")
        lunch = Category.objects.create(name="Обід")
        dinner = Category.objects.create(name="Вечеря")
        salad = Category.objects.create(name="Салати")


        def ing(name, unit):
            return Ingredient.objects.create(name=name, unit=unit)

        egg = ing("Яйце", "pcs")
        milk = ing("Молоко", "l")
        flour = ing("Борошно", "g")
        sugar = ing("Цукор", "g")
        salt = ing("Сіль", "g")
        oil = ing("Олія", "ml")
        potato = ing("Картопля", "kg")
        chicken = ing("Курка", "g")
        rice = ing("Рис", "g")
        cheese = ing("Сир", "g")
        tomato = ing("Помідор", "pcs")
        cucumber = ing("Огірок", "pcs")


        r = Recipe.objects.create(
            title="Омлет",
            instructions="Збити яйця з молоком, посолити та обсмажити",
            author=user,
            servings=1
        )
        r.categories.add(breakfast)

        RecipeIngredient.objects.create(recipe=r, ingredient=egg, quantity=3)
        RecipeIngredient.objects.create(recipe=r, ingredient=milk, quantity=0.2)
        RecipeIngredient.objects.create(recipe=r, ingredient=salt, quantity=2)


        r = Recipe.objects.create(
            title="Млинці",
            instructions="Замісити тісто та смажити",
            author=user,
            servings=3
        )
        r.categories.add(breakfast)

        RecipeIngredient.objects.create(recipe=r, ingredient=flour, quantity=200)
        RecipeIngredient.objects.create(recipe=r, ingredient=milk, quantity=0.5)
        RecipeIngredient.objects.create(recipe=r, ingredient=egg, quantity=2)
        RecipeIngredient.objects.create(recipe=r, ingredient=sugar, quantity=20)

        r = Recipe.objects.create(
            title="Суп курячий",
            instructions="Зварити курку та овочі",
            author=user,
            servings=4
        )
        r.categories.add(lunch)

        RecipeIngredient.objects.create(recipe=r, ingredient=chicken, quantity=400)
        RecipeIngredient.objects.create(recipe=r, ingredient=potato, quantity=0.5)
        RecipeIngredient.objects.create(recipe=r, ingredient=salt, quantity=5)


        r = Recipe.objects.create(
            title="Плов",
            instructions="Обсмажити м'ясо, додати рис і воду",
            author=user,
            servings=4
        )
        r.categories.add(dinner)

        RecipeIngredient.objects.create(recipe=r, ingredient=rice, quantity=300)
        RecipeIngredient.objects.create(recipe=r, ingredient=chicken, quantity=400)
        RecipeIngredient.objects.create(recipe=r, ingredient=oil, quantity=30)


        r = Recipe.objects.create(
            title="Овочевий салат",
            instructions="Порізати овочі і перемішати",
            author=user,
            servings=2
        )
        r.categories.add(salad)

        RecipeIngredient.objects.create(recipe=r, ingredient=tomato, quantity=2)
        RecipeIngredient.objects.create(recipe=r, ingredient=cucumber, quantity=2)
        RecipeIngredient.objects.create(recipe=r, ingredient=oil, quantity=10)

        r = Recipe.objects.create(
            title="Паста з сиром",
            instructions="Відварити пасту і додати сир",
            author=user,
            servings=2
        )
        r.categories.add(dinner)

        RecipeIngredient.objects.create(recipe=r, ingredient=flour, quantity=200)
        RecipeIngredient.objects.create(recipe=r, ingredient=cheese, quantity=100)

        r = Recipe.objects.create(
            title="Картопля смажена",
            instructions="Посмажити картоплю",
            author=user,
            servings=2
        )
        r.categories.add(dinner)

        RecipeIngredient.objects.create(recipe=r, ingredient=potato, quantity=1)
        RecipeIngredient.objects.create(recipe=r, ingredient=oil, quantity=20)


        r = Recipe.objects.create(
            title="Яєчня",
            instructions="Посмажити яйця",
            author=user,
            servings=1
        )
        r.categories.add(breakfast)

        RecipeIngredient.objects.create(recipe=r, ingredient=egg, quantity=2)
        RecipeIngredient.objects.create(recipe=r, ingredient=oil, quantity=10)

        self.stdout.write(self.style.SUCCESS("FULL SEED ГОТОВИЙ"))