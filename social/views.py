from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
import json
from .models import Community, CommunityMember, Post, PostImage, Comment
from .forms import CommunityForm, PostForm

from recipes.models import Recipe

@login_required
def community_list(request):
    communities = Community.objects.all().order_by("name")
    return render(request, "social/community_list.html", {"communities": communities})


@login_required
def community_detail(request, community_id: int):
    c = get_object_or_404(Community, id=community_id)

    posts = c.posts.select_related("author").prefetch_related("images").order_by("-created_at")

    is_member = CommunityMember.objects.filter(
        community=c,
        user=request.user
    ).exists()

    return render(request, "social/community_detail.html", {
        "community": c,
        "posts": posts,
        "is_member": is_member
    })


@login_required
def community_join(request, community_id: int):
    c = get_object_or_404(Community, id=community_id)

    CommunityMember.objects.get_or_create(
        community=c,
        user=request.user
    )

    return redirect("community_detail", community_id=c.id)



@login_required
def post_create(request, community_id: int):
    c = get_object_or_404(Community, id=community_id)

    if request.method == "POST":
        form = PostForm(request.POST)
        files = request.FILES.getlist("images")

        if form.is_valid():
            post = form.save(commit=False)
            post.community = c
            post.author = request.user
            post.save()

            for f in files:
                PostImage.objects.create(post=post, image=f)

            return redirect("community_detail", community_id=c.id)
    else:
        form = PostForm()

    return render(request, "social/post_create.html", {
        "form": form,
        "community": c
    })



@login_required
def community_create(request):
    if request.method == "POST":
        form = CommunityForm(request.POST)

        if form.is_valid():
            c = form.save()

            CommunityMember.objects.get_or_create(
                community=c,
                user=request.user
            )

            return redirect("community_detail", community_id=c.id)
    else:
        form = CommunityForm()

    return render(request, "social/community_list.html", {
        "form": form,
        "create_mode": True
    })


@login_required
@require_POST
def like_recipe(request, recipe_id):
    recipe = get_object_or_404(Recipe, id=recipe_id)

    if request.user in recipe.likes.all():
        recipe.likes.remove(request.user)
        liked = False
    else:
        recipe.likes.add(request.user)
        liked = True

    return JsonResponse({
        "success": True,
        "liked": liked,
        "count": recipe.likes.count()
    })


@login_required
@require_POST
def like_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)

    if request.user in post.likes.all():
        post.likes.remove(request.user)
        liked = False
    else:
        post.likes.add(request.user)
        liked = True

    return JsonResponse({
        "success": True,
        "liked": liked,
        "count": post.likes.count()
    })

@login_required
@require_POST
def add_comment(request, post_id):
    post = get_object_or_404(Post, id=post_id)

    text = request.POST.get("text")

    if not text:
        return JsonResponse({"success": False})

    comment = Comment.objects.create(
        post=post,
        user=request.user,
        text=text
    )

    return JsonResponse({
        "success": True,
        "user": comment.user.username,
        "text": comment.text,
        "date": comment.created_at.strftime("%d.%m.%Y %H:%M")
    })
@login_required
@csrf_exempt
@require_POST
def share_recipe(request):
    try:
        data = json.loads(request.body)

        recipe_id = data.get("recipe_id")
        community_id = data.get("community_id")

        recipe = get_object_or_404(Recipe, id=recipe_id)
        community = get_object_or_404(Community, id=community_id)

        # перевірка чи користувач в спільноті
        if not CommunityMember.objects.filter(
            user=request.user,
            community=community
        ).exists():
            return JsonResponse({
                "success": False,
                "error": "not_member"
            })

        Post.objects.create(
            community=community,
            author=request.user,
            content=f"Рецепт: {recipe.title}",
            recipe=recipe
        )

        return JsonResponse({"success": True})

    except Exception as e:
        print("SHARE ERROR:", e)
        return JsonResponse({"success": False})