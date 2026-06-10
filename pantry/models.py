from django.db import models
from django.contrib.auth.models import User
from recipes.models import Ingredient


class PantryItem(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="inventory"
    )

    ingredient = models.ForeignKey(
        Ingredient,
        on_delete=models.CASCADE
    )

    quantity = models.FloatField(default=0)

    unit = models.CharField(max_length=20, default="г")

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("user", "ingredient")

    def __str__(self):
        return f"{self.user.username} — {self.ingredient.name} ({self.quantity}{self.unit})"