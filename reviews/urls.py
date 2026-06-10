from django.urls import path
from .views import review_create_or_update

urlpatterns = [
    path("recipe/<int:recipe_id>/", review_create_or_update, name="review_form"),
]
