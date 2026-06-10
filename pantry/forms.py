from django import forms
from .models import PantryItem
from recipes.models import Ingredient


class PantryForm(forms.ModelForm):
    ingredient = forms.ModelChoiceField(
        queryset=Ingredient.objects.all(),
        required=False,
        label="Обрати інгредієнт"
    )

    new_ingredient = forms.CharField(
        required=False,
        label="Або додати новий інгредієнт"
    )

    class Meta:
        model = PantryItem
        fields = ["ingredient", "quantity"]

    def clean(self):
        cleaned_data = super().clean()
        ingredient = cleaned_data.get("ingredient")
        new_ingredient = cleaned_data.get("new_ingredient")

        if not ingredient and not new_ingredient:
            raise forms.ValidationError(
                "Обери існуючий інгредієнт або введи новий."
            )

        return cleaned_data