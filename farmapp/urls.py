from django.urls import path
from . import views

urlpatterns = [
    path('', views.homepage, name='homepage'), 
    path('add-product/', views.add_product, name='add_product'),
    path('contact/', views.contact, name='contact'),
    # Authentication
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    # Cart & Orders
    path('cart/add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.view_cart, name='view_cart'),
    path('cart/checkout/', views.checkout, name='checkout'),
    # Order Management
    path('orders/', views.my_orders, name='my_orders'),
    path('orders/<int:order_id>/', views.order_detail, name='order_detail'),
    path('orders/<int:order_id>/update-status/', views.update_order_status, name='update_order_status'),
    path('admin/orders/', views.all_orders, name='all_orders'),
    # MPESA endpoints
    path('payments/mpesa/checkout/<int:order_id>/', views.mpesa_checkout, name='mpesa_checkout'),
    path('payments/mpesa/callback/', views.mpesa_callback, name='mpesa_callback'),
    path('payments/mpesa/simulate/<int:order_id>/', views.mpesa_simulate, name='mpesa_simulate'),
]
