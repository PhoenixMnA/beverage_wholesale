import json
import uuid
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse  # NEW: For sending async responses to JavaScript
from django.contrib.auth import login, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Sum
from .models import Category, Product, Customer, Order, OrderItem

# 1. Homepage View (UPDATED FOR SEARCH)
def homepage(request):
    categories = Category.objects.all()
    products = Product.objects.all()
    
    # Capture the text entered into the search input box
    search_query = request.GET.get('search')
    if search_query:
        products = products.filter(name__icontains=search_query)
        
    context = {
        'categories': categories,
        'products': products,
        'search_query': search_query  # Passes the text back so the input box stays filled
    }
    return render(request, 'shop/index.html', context)
    
# 2. About Page View
def about(request):
    return render(request, 'shop/about.html')

# 3. FAQ Page View
def faq(request):
    return render(request, 'shop/faq.html')

# 4. Contact Page View
def contact(request):
    return render(request, 'shop/contact.html')

# 5. Grouping View: Shows products filtered by a specific category
def category_detail(request, slug):
    categories = Category.objects.all() 
    category = get_object_or_404(Category, slug=slug)
    products = Product.objects.filter(category=category) 
    
    context = {
        'categories': categories,
        'category': category,
        'products': products
    }
    return render(request, 'shop/category_detail.html', context)

# 6. User Registration View
def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  
            return redirect('homepage')
    else:
        form = UserCreationForm()
    return render(request, 'shop/register.html', {'form': form})

# 7. User Login View
def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('homepage')
    else:
        form = AuthenticationForm()
    return render(request, 'shop/login.html', {'form': form})

# 8. User Logout View
def logout_view(request):
    logout(request)
    return redirect('homepage')

# 9. The Shopping Cart View
def cart_view(request):
    if request.user.is_authenticated:
        customer, created = Customer.objects.get_or_create(user=request.user)
        order, created = Order.objects.get_or_create(customer=customer, complete=False)
        items = order.items.all()
    else:
        items = []
        order = {'get_cart_total': 0, 'get_cart_items': 0}
        
    context = {'items': items, 'order': order}
    return render(request, 'shop/cart.html', context)

# 10. The Checkout Summary View
@login_required(login_url='login')
def checkout_view(request):
    customer, created = Customer.objects.get_or_create(user=request.user)  # Safely handle customer mapping
    order, created = Order.objects.get_or_create(customer=customer, complete=False)
    
    if request.method == 'POST':
        order.complete = True
        order.transaction_id = str(uuid.uuid4())
        order.save()
        return render(request, 'shop/order_success.html', {'order': order})
        
    context = {'items': order.items.all(), 'order': order}
    return render(request, 'shop/checkout.html', context)

# 11. Secure Sales Report View
@user_passes_test(lambda u: u.is_staff, login_url='login')
def sales_report_view(request):
    completed_orders = Order.objects.filter(complete=True)
    
    total_sales = 0
    for order in completed_orders:
        for item in order.items.all():
            total_sales += item.get_total
            
    total_cases_sold = OrderItem.objects.filter(order__complete=True).aggregate(Sum('quantity'))['quantity__sum'] or 0

    context = {
        'orders': completed_orders,
        'total_sales': total_sales,
        'total_cases_sold': total_cases_sold
    }
    return render(request, 'shop/sales_report.html', context)

# 12. Asynchronous Item Update View (NEW)
def update_item(request):
    if request.method != 'POST':
        return JsonResponse({'status': 'invalid method'}, status=400)
        
    if not request.user.is_authenticated:
        return JsonResponse({'status': 'unauthorized'}, status=401)

    try:
        data = json.loads(request.body)
        product_id = data.get('productId')
        action = data.get('action')
        
        customer, created = Customer.objects.get_or_create(user=request.user)
        product = Product.objects.get(id=product_id)
        order, created = Order.objects.get_or_create(customer=customer, complete=False)
        order_item, created = OrderItem.objects.get_or_create(order=order, product=product)
        
        if action == 'add':
            order_item.quantity += 1
        elif action == 'remove':
            order_item.quantity -= 1
            
        order_item.save()
        
        if order_item.quantity <= 0:
            order_item.delete()
            
        return JsonResponse({'status': 'success', 'cart_items': order.get_cart_items})
        
    except (ValueError, Product.DoesNotExist) as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)