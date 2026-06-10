from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views

from core import home

urlpatterns = [
    path("admin/", admin.site.urls),

    path("", home, name="home"),

    path("login/", auth_views.LoginView.as_view(template_name="core/home.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),

    path("recipes/", include("recipes.urls")),
    path("pantry/", include("pantry.urls")),
    path("shopping/", include("shopping.urls")),
    path("reviews/", include("reviews.urls")),
    path("communities/", include("social.urls")),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
