from django.urls import path
from . import views

urlpatterns = [
    path("", views.pantry_list, name="pantry"),          # HTML
    path("api/", views.pantry_api, name="pantry_api"),   # JSON
    path("create/", views.pantry_create, name="pantry_create"),
    path("update/<int:item_id>/", views.pantry_update, name="pantry_update"),
    path("delete/<int:item_id>/", views.pantry_delete, name="pantry_delete"),
]