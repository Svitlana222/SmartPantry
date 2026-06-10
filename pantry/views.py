from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.db.models import Q

from .models import PantryItem
from recipes.models import Ingredient

@login_required
def pantry_list(request):
    return render(request, "pantry/pantry.html")

@login_required
def pantry_api(request):
    query = request.GET.get("q", "")

    items = PantryItem.objects.filter(
        user=request.user
    ).select_related("ingredient")

    if query:
        items = items.filter(
            Q(ingredient__name__icontains=query)
        )

    data = []

    for item in items:
        data.append({
            "id": item.id,
            "name": item.ingredient.name,
            "quantity": item.quantity,
            "unit": item.unit,  # 🔥 беремо з PantryItem
        })

    return JsonResponse({"items": data})


@login_required
@require_POST
def pantry_create(request):
    name = request.POST.get("name")
    quantity = request.POST.get("quantity")
    unit = request.POST.get("unit")

    if not name or not quantity:
        return JsonResponse({"success": False})

    try:
        quantity = float(quantity)
    except:
        return JsonResponse({"success": False})

    ingredient, _ = Ingredient.objects.get_or_create(name=name)

    PantryItem.objects.update_or_create(
        user=request.user,
        ingredient=ingredient,
        defaults={
            "quantity": quantity,
            "unit": unit or "г"
        }
    )

    return JsonResponse({"success": True})


@login_required
@require_POST
def pantry_delete(request, item_id):
    PantryItem.objects.filter(
        id=item_id,
        user=request.user
    ).delete()

    return JsonResponse({"success": True})

@login_required
@require_POST
def pantry_update(request, item_id):
    quantity = request.POST.get("quantity")

    try:
        quantity = float(quantity)
    except:
        return JsonResponse({"success": False})

    item = PantryItem.objects.get(
        id=item_id,
        user=request.user
    )

    item.quantity = quantity
    item.save()

    return JsonResponse({"success": True})