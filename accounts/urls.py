from django.urls import path
from . import views

urlpatterns = [

    path("signup/", views.signup_view, name="signup"),


    path("profile/", views.profile_view),
    path("profile/edit/", views.profile_edit),
    path("profile/password/", views.change_password),
]