from django.urls import path
from . import views

urlpatterns = [
    path("", views.community_list, name="community_list"),
    path("create/", views.community_create, name="community_create"),
    path("<int:community_id>/", views.community_detail, name="community_detail"),
    path("<int:community_id>/join/", views.community_join, name="community_join"),
    path("<int:community_id>/post/", views.post_create, name="post_create"),
    path("share/", views.share_recipe),
    path("comment/<int:post_id>/", views.add_comment, name="add_comment"),
    path("like-post/<int:post_id>/", views.like_post, name="like_post"),
]