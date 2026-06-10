from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import update_session_auth_hash, login
from django.contrib.auth.forms import PasswordChangeForm

from .models import Profile
from .forms import CustomSignupForm


def signup_view(request):
    if request.method == "POST":
        form = CustomSignupForm(request.POST)

        if form.is_valid():
            user = form.save()

            Profile.objects.get_or_create(user=user)


            login(request, user)

            return redirect("/")  # на головну
    else:
        form = CustomSignupForm()

    return render(request, "registration/signup.html", {
        "form": form
    })

@login_required
def profile_view(request):
    return render(request, "accounts/profile.html")


@login_required
def profile_edit(request):
    user = request.user


    profile, _ = Profile.objects.get_or_create(user=user)

    if request.method == "POST":
        user.username = request.POST.get("username")
        user.email = request.POST.get("email")

        if "avatar" in request.FILES:
            profile.avatar = request.FILES["avatar"]

        profile.bio = request.POST.get("bio", "")

        user.save()
        profile.save()

        return redirect("/accounts/profile/")

    return render(request, "accounts/profile_edit.html", {
        "user": user,
        "profile": profile
    })

@login_required
def change_password(request):
    if request.method == "POST":
        form = PasswordChangeForm(request.user, request.POST)

        if form.is_valid():
            user = form.save()

            update_session_auth_hash(request, user)

            return redirect("/accounts/profile/")
    else:
        form = PasswordChangeForm(request.user)

    return render(request, "accounts/change_password.html", {
        "form": form
    })