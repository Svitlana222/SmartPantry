from django import forms
from .models import Recipe, RecipeIngredient, Ingredient, Category


class RecipeForm(forms.ModelForm):

    categories = forms.ModelMultipleChoiceField(
        queryset=Category.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        required=False
    )

    class Meta:
        model = Recipe
        fields = [
            "title",
            "description",
            "instructions",
            "servings",
            "image",
            "categories",


            "calories",
            "protein",
            "fat",
            "carbs",
        ]

        widgets = {
            "title": forms.TextInput(attrs={
                "class": "input",
                "placeholder": "Назва рецепта"
            }),
            "description": forms.Textarea(attrs={
                "class": "input",
                "placeholder": "Короткий опис",
                "rows": 3
            }),
            "instructions": forms.Textarea(attrs={
                "class": "input",
                "placeholder": "Як готувати...",
                "rows": 6
            }),
            "servings": forms.NumberInput(attrs={
                "class": "input",
                "min": 1
            }),

            "calories": forms.NumberInput(attrs={"class": "input", "placeholder": "Ккал"}),
            "protein": forms.NumberInput(attrs={"class": "input", "placeholder": "Білки"}),
            "fat": forms.NumberInput(attrs={"class": "input", "placeholder": "Жири"}),
            "carbs": forms.NumberInput(attrs={"class": "input", "placeholder": "Вуглеводи"}),
        }


class RecipeIngredientForm(forms.ModelForm):

    name = forms.CharField(
        label="Інгредієнт",
        widget=forms.TextInput(attrs={
            "class": "input",
            "placeholder": "Наприклад: картопля"
        })
    )


    UNIT_CHOICES = [
        ("г", "г"),
        ("кг", "кг"),
        ("мл", "мл"),
        ("л", "л"),
        ("шт", "шт"),
    ]

    unit = forms.ChoiceField(
        label="Одиниця",
        choices=UNIT_CHOICES,
        widget=forms.Select(attrs={"class": "input"})
    )

    class Meta:
        model = RecipeIngredient
        fields = [
            "name",
            "quantity",
            "unit",
            "weight",
            "is_critical",
        ]

        widgets = {
            "quantity": forms.NumberInput(attrs={
                "class": "input",
                "placeholder": "Кількість",
                "step": "0.1",
                "min": 0
            }),

            "weight": forms.NumberInput(attrs={
                "class": "input",
                "step": "0.1",
                "min": 0,
                "max": 5,
                "placeholder": "Важливість (0-5)"
            }),

            "is_critical": forms.CheckboxInput(attrs={
                "class": "checkbox"
            }),
        }


    def clean_name(self):
        name = self.cleaned_data.get("name")
        if not name:
            raise forms.ValidationError("Введіть назву інгредієнта")
        return name.lower().strip()

    def clean_quantity(self):
        qty = self.cleaned_data.get("quantity")
        if qty is not None and qty <= 0:
            raise forms.ValidationError("Кількість має бути більше 0")
        return qty

    def clean_weight(self):
        weight = self.cleaned_data.get("weight")
        if weight is not None and weight < 0:
            raise forms.ValidationError("Вага не може бути менше 0")
        return weight

    # 🔥 ГОЛОВНА ЛОГІКА
    def save(self, commit=True):
        name = self.cleaned_data["name"]
        unit = self.cleaned_data["unit"]

        # 🔥 шукаємо або створюємо інгредієнт
        ingredient, _ = Ingredient.objects.get_or_create(
            name=name,
            defaults={"unit": unit}
        )

        obj = super().save(commit=False)
        obj.ingredient = ingredient

        if commit:
            obj.save()

        return obj


# ==========================================================
# 🔹 ПОВНИЙ ІНГРЕДІЄНТ (ОПЦІЙНО)
# ==========================================================

class IngredientFullForm(forms.ModelForm):

    UNIT_CHOICES = [
        ("г", "г"),
        ("кг", "кг"),
        ("мл", "мл"),
        ("л", "л"),
        ("шт", "шт"),
    ]

    unit = forms.ChoiceField(
        choices=UNIT_CHOICES,
        widget=forms.Select(attrs={"class": "input"})
    )

    class Meta:
        model = Ingredient
        fields = [
            "name",
            "unit",
            "calories",
            "protein",
            "fat",
            "carbs"
        ]

        widgets = {
            "name": forms.TextInput(attrs={"class": "input"}),

            "calories": forms.NumberInput(attrs={"class": "input"}),
            "protein": forms.NumberInput(attrs={"class": "input"}),
            "fat": forms.NumberInput(attrs={"class": "input"}),
            "carbs": forms.NumberInput(attrs={"class": "input"}),
        }