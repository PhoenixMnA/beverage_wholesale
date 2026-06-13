from django.urls import path
from . import views

urlpatterns = [
    path('', views.homepage, name='homepage'),
    path('about/', views.about, name='about'),
    path('faq/', views.faq, name='faq'),
    path('contact/', views.contact, name='contact'),
    path('category/<slug:slug>/', views.category_detail, name='category_detail'),
    
    # New Authentication Routes
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # --- ADDED E-COMMERCE ROUTES START HERE ---
    path('cart/', views.cart_view, name='cart'),
    path('checkout/', views.checkout_view, name='checkout'),
    path('management/sales-report/', views.sales_report_view, name='sales_report'),
    
    # NEW: Asynchronous Cart Routing Endpoint
    path('update_item/', views.update_item, name='update_item'),
    # --- ADDED E-COMMERCE ROUTES END HERE ---
]