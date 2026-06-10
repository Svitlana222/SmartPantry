from django import forms
from .models import Review

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ["rating", "comment"]

        widgets = {
            "rating": forms.Select(choices=[
                (5, "5 ⭐"),
                (4, "4 ⭐"),
                (3, "3 ⭐"),
                (2, "2 ⭐"),
                (1, "1 ⭐"),
            ], attrs={"class": "input"}),

            "comment": forms.Textarea(attrs={
                "class": "input",
                "rows": 3
            })
        }