from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.csrf import csrf_exempt
from .models import Book, CartItem
from account.decorators import jwt_required

 # Optional (depends on how you handle CSRF + JWT)

@csrf_exempt   # Optional (depends on how you handle CSRF + JWT)
@jwt_required
def add_to_cart(request, book_id):
    if request.method == "POST":
        user = request.user
        book = get_object_or_404(Book, id=book_id)

        # Add the selected book to the user's cart or increase the quantity
        cart_item, created = CartItem.objects.get_or_create(user=user, book=book) 
        if not created:
            cart_item.quantity += 1
            cart_item.save()

        # Get the updated cart count for the user
        count = CartItem.objects.filter(user=user).count()

        return JsonResponse({'success': True, 'cart_count': count})

    return JsonResponse({'error': 'Invalid method'}, status=405)

from django.views.decorators.http import require_POST
from django.http import JsonResponse
from django.shortcuts import get_object_or_404

 # Optional if you're using JWT-only

@jwt_required
@require_POST
def update_cart(request, item_id):
    # Make sure users can only modify their own cart item
    cart_item = get_object_or_404(
        CartItem.objects.select_related("book"),
        id=item_id, 
        user=request.user
    )
    
    action = request.POST.get("action")

    removed = False

    if action == "increase":
        cart_item.quantity += 1
        cart_item.save()

    elif action == "decrease":
        if cart_item.quantity > 1:
            cart_item.quantity -= 1
            cart_item.save()
        else:
            # quantity == 1 → decrease should remove the item
            cart_item.delete()
            removed = True

    elif action == "remove":
        cart_item.delete()
        removed = True

    else:
        return JsonResponse({'success': False, 'error': 'Invalid action'}, status=400)

    # Recalculate totals after the operation
    cart_items = CartItem.objects.filter(user=request.user).select_related("book")
    total = sum((item.book.price or 0) * item.quantity for item in cart_items)  # calculate the grand total
    # item_count = cart_items.count()                       # distinct line items
    # quantity_count = sum(item.quantity for item in cart_items)  # total units

    # Build response
    resp = {
        'success': True,
        # 'cart_count': item_count,
        # 'cart_quantity': quantity_count,
        'total': float(total),
        'removed': removed,
    }

    if not removed:
        resp.update({
            'quantity': cart_item.quantity,
            'total_item': float(cart_item.book.price * cart_item.quantity), #when click on + or - ,for that book row price is calculated
        })

    return JsonResponse(resp)

from django.shortcuts import render
from .models import CartItem
@jwt_required
def cart_detail(request):
    user = request.user
    cart_items = CartItem.objects.filter(user=user).select_related("book")

    data = [
        {
            "id": item.id,
            "title": item.book.title,
            "price": float(item.book.price),
            "quantity": item.quantity,
            "total": float(item.book.price * item.quantity),  # peer book row wise total
        }
        for item in cart_items
    ]

    total = sum(item['total'] for item in data) # grand total
 
    # 👇 capture subject if passed in URL (?subject=Math)
    # subject = request.GET.get("subject", "")

    return render(request, 'cart/cart_details.html', {
        'cart': data,
        'total': total,
        # 'last_subject': subject
    })

from django.views.decorators.http import require_POST
@jwt_required 

def checkout(request):
    user = request.user
    cart_items = CartItem.objects.filter(user=user).select_related("book")
    
    if not cart_items.exists():
        return render(request, 'cart/checkout.html', {
            'total': 0 
        })
    
    total = sum(item.book.price * item.quantity for item in cart_items)

    return render(request, 'cart/checkout.html', {
        'total': total
    })



