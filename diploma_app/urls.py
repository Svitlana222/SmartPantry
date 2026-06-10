from django.contrib import admin
from django.urls import path, include
from core.views import home
from django.shortcuts import redirect
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    path("admin/", admin.site.urls),
    path("", home, name="home"),

    path("accounts/", include("django.contrib.auth.urls")),
    path("shopping/", lambda request: redirect("/recipes/")),
    path("pantry/", include("pantry.urls")),
    path("recipes/", include("recipes.urls")),
    path("reviews/", include("reviews.urls")),

    path("social/", include("social.urls")),
    path("accounts/", include("accounts.urls")),
    path("communities/", include("social.urls")),

]
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

