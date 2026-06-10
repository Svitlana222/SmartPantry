from django.urls import path
from . import views

urlpatterns = [

    path("", views.recipe_list, name="recipe_list"),
    path("<int:recipe_id>/", views.recipe_detail, name="recipe_detail"),

    path("create/", views.recipe_create, name="recipe_create"),
    path("<int:recipe_id>/ingredients/", views.recipe_add_ingredients, name="recipe_add_ingredients"),

    path("categories/", views.category_list, name="category_list"),
    path("categories/<int:category_id>/", views.recipes_by_category, name="recipes_by_category"),
    path("manage/", views.manage_recipes, name="manage_recipes"),

    path("ai/", views.ai_recommendations, name="ai_recommendations"),
    path("smart/", views.smart_recommendations_view, name="smart_recommendations"),
    path("recommendations/", views.ai_recommendations, name="recommendations"),


    path("saved/", views.saved_recipes, name="saved_recipes"),
    path("cooked/", views.cooked_recipes, name="cooked_recipes"),


    path("table/api/", views.recipe_table_api, name="recipe_table_api"),

    path("api/save/<int:recipe_id>/", views.save_recipe, name="save_recipe"),
    path("api/cook/<int:recipe_id>/", views.cook_recipe),
    path("api/add-to-pantry/<int:recipe_id>/", views.add_to_pantry_from_recipe),

    path("api/create/", views.recipe_create_api, name="recipe_create_api"),
    path("api/update/<int:recipe_id>/", views.recipe_update_api, name="recipe_update_api"),
    path("api/delete/<int:recipe_id>/", views.recipe_delete_api, name="recipe_delete_api"),


    path("api/<int:recipe_id>/ingredients/", views.recipe_ingredients_api, name="recipe_ingredients_api"),
    path("api/<int:recipe_id>/ingredients/add/", views.recipe_add_ingredient_api, name="recipe_add_ingredient_api"),
    path("api/ingredient/delete/<int:ri_id>/", views.recipe_delete_ingredient_api, name="recipe_delete_ingredient_api"),
    path("api/shopping/delete/<int:list_id>/", views.delete_shopping_list),
    path("api/shopping/finish/<int:list_id>/", views.finish_shopping_list),
    path("shopping/", views.shopping_lists),
    path("ingredients/search/", views.ingredient_search_api),
    path("add-from-post/<int:post_id>/", views.add_recipe_from_post, name="add_from_post"),
    path("api/shopping/missing/<int:recipe_id>/", views.add_missing_to_list),
    path("api/shopping/create/", views.create_shopping_list),
    path("api/shopping/add/<int:recipe_id>/", views.add_recipe_to_list),
    path("api/shopping/toggle/<int:item_id>/", views.toggle_item),
    path("add-from-pantry/<int:recipe_id>/", views.add_from_pantry_to_recipe),
    path("api/shopping/lists/", views.shopping_lists_api, name="shopping_lists_api"),
    path("api/shopping/create/", views.shopping_list_create, name="shopping_list_create"),
    path("api/shopping/add/<int:recipe_id>/", views.add_recipe_to_shopping_list, name="add_recipe_to_shopping_list"),
]