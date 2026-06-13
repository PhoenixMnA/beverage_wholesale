from .models import Customer, Order

def cart_global_count(request):
    if request.user.is_authenticated:
        customer, created = Customer.objects.get_or_create(user=request.user)
        order, created = Order.objects.get_or_create(customer=customer, complete=False)
        cart_items = order.get_cart_items
    else:
        cart_items = 0
        
    return {'global_cart_count': cart_items}