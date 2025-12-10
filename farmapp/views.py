from django.shortcuts import render, redirect, get_object_or_404
from .models import Product
from .forms import ProductForm
from .decorators import farmer_required
import os
from django.conf import settings
from django.utils.text import slugify
from django.templatetags.static import static
from decimal import Decimal
from django.utils import timezone
from django.http import JsonResponse, HttpResponse
import json
from .models import Order, OrderItem
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import CustomUserCreationForm


# -------------------------------
# Homepage View
# -------------------------------
def homepage(request):
    """
    Display all products on the homepage with optional
    search and category filter functionality.
    """
    # Get search query and selected category from GET parameters
    search_query = request.GET.get('q', '')
    selected_category = request.GET.get('category', '')

    # Start with all products
    products = Product.objects.all()

    # Apply search filter
    if search_query:
        products = products.filter(name__icontains=search_query)

    # Apply category filter
    if selected_category:
        products = products.filter(category=selected_category)

    # Get category choices for filter buttons
    categories = Product.CATEGORY_CHOICES

    context = {
        'products': products,
        'categories': categories,
        'selected_category': selected_category,
        'search_query': search_query,
    }

    # Attach a static fallback image URL to products that lack an accessible uploaded image
    static_images_dir = os.path.join(settings.BASE_DIR, 'farmapp', 'static', 'farmapp', 'images')
    media_root = getattr(settings, 'MEDIA_ROOT', None)
    for product in products:
        use_uploaded = False
        if getattr(product, 'image', None) and getattr(product.image, 'name', None):
            # if MEDIA_ROOT is set and the file exists there, use the uploaded image
            if media_root:
                uploaded_path = os.path.join(media_root, product.image.name)
                if os.path.exists(uploaded_path):
                    use_uploaded = True

        if use_uploaded:
            product.image_missing = False
            product.static_image = None
        else:
            product.image_missing = True
            # try to find a matching static image based on slugified product name
            base = slugify(product.name)
            chosen = None
            for ext in ('.jpg', '.jpeg', '.png'):
                candidate = base + ext
                if os.path.exists(os.path.join(static_images_dir, candidate)):
                    chosen = candidate
                    break
            if not chosen:
                # try looser matching: check if any static filename contains parts of the slug
                try:
                    for fname in os.listdir(static_images_dir):
                        lname = fname.lower()
                        parts = base.split('-')
                        if base in lname:
                            chosen = fname
                            break
                        for p in parts:
                            if p and p in lname:
                                chosen = fname
                                break
                        if chosen:
                            break
                except FileNotFoundError:
                    chosen = None
                if not chosen:
                    chosen = 'farm-banner.png'
            product.static_image = static(f'farmapp/images/{chosen}')

    return render(request, 'farmapp/home.html', context)


# -------------------------------
# Add Product View
# -------------------------------
@farmer_required
def add_product(request):
    """
    Allows the admin/user to add a new product using ProductForm.
    Handles both GET (display form) and POST (submit form) requests.
    """
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)  # Handle image uploads
        if form.is_valid():
            form.save()  # Save product to the database
            return redirect('homepage')  # Redirect to homepage after adding
    else:
        form = ProductForm()  # Empty form for GET request

    context = {
        'form': form
    }
    return render(request, 'farmapp/add_product.html', context)


# -------------------------------
# Contact Page View
# -------------------------------
def contact(request):
    """
    Render the contact page.
    """
    return render(request, 'farmapp/contact.html')


# -------------------------------
# Authentication Views
# -------------------------------
def register_view(request):
    """User registration view"""
    if request.user.is_authenticated:
        return redirect('homepage')
    
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful! Welcome to AgriLink.')
            return redirect('homepage')
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'farmapp/register.html', {'form': form})


def login_view(request):
    """User login view"""
    if request.user.is_authenticated:
        return redirect('homepage')
    
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {username}!')
                next_url = request.GET.get('next', 'homepage')
                return redirect(next_url)
    else:
        form = AuthenticationForm()
    
    return render(request, 'farmapp/login.html', {'form': form})


def logout_view(request):
    """User logout view"""
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('homepage')


# -------------------------------
# Cart and Checkout Views
# -------------------------------
@login_required(login_url='login')
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    
    # Check stock availability
    if product.stock <= 0:
        messages.error(request, f'{product.name} is out of stock.')
        return redirect('homepage')
    
    cart = request.session.get('cart', {})
    cart_item = cart.get(str(product_id), {'quantity': 0, 'price': str(product.price)})
    
    # Check if adding one more exceeds stock
    new_quantity = cart_item.get('quantity', 0) + 1
    if new_quantity > product.stock:
        messages.warning(request, f'Only {product.stock} units of {product.name} available.')
        return redirect('view_cart')
    
    cart_item['quantity'] = new_quantity
    cart[str(product_id)] = cart_item
    request.session['cart'] = cart
    messages.success(request, f'{product.name} added to cart!')
    return redirect('homepage')


def view_cart(request):
    cart = request.session.get('cart', {})
    items = []
    total = Decimal('0')
    for pid, data in cart.items():
        try:
            prod = Product.objects.get(id=int(pid))
            qty = int(data.get('quantity', 0))
            price = Decimal(str(data.get('price', prod.price or 0)))
            items.append({'product': prod, 'quantity': qty, 'price': price, 'line_total': price * qty})
            total += price * qty
        except Product.DoesNotExist:
            continue
    return render(request, 'farmapp/cart.html', {'items': items, 'total': total})


@login_required(login_url='login')
def checkout(request):
    cart = request.session.get('cart', {})
    if not cart:
        messages.warning(request, 'Your cart is empty.')
        return redirect('view_cart')
    
    # Get user profile details
    profile = request.user.profile
    
    # create order with customer details
    order = Order.objects.create(
        user=request.user, 
        status='placed',
        payment_method=profile.preferred_payment_method,
        delivery_location=profile.location,
        customer_phone=profile.phone
    )
    total = Decimal('0')
    for pid, data in cart.items():
        prod = get_object_or_404(Product, id=int(pid))
        qty = int(data.get('quantity', 0))
        price = Decimal(str(data.get('price', prod.price or 0)))
        OrderItem.objects.create(order=order, product=prod, quantity=qty, price=price)
        total += price * qty
    order.total = total
    order.save()
    # clear session cart
    request.session['cart'] = {}
    messages.success(request, f'Order #{order.id} placed successfully! Total: Ksh {total:,.2f}')
    return redirect('order_detail', order_id=order.id)


def mpesa_checkout(request, order_id):
    """Initiate MPESA STK Push via Safaricom Daraja. Requires env vars:
    MPESA_CONSUMER_KEY, MPESA_CONSUMER_SECRET, MPESA_SHORTCODE, MPESA_PASSKEY
    """
    order = Order.objects.get(id=order_id)
    # Build callback URL
    callback_url = request.build_absolute_uri('/payments/mpesa/callback/')

    # Read credentials from environment
    consumer_key = os.environ.get('MPESA_CONSUMER_KEY')
    consumer_secret = os.environ.get('MPESA_CONSUMER_SECRET')
    short_code = os.environ.get('MPESA_SHORTCODE')
    passkey = os.environ.get('MPESA_PASSKEY')
    if not all([consumer_key, consumer_secret, short_code, passkey]):
        # Not configured - show instructions
        return render(request, 'farmapp/mpesa_not_configured.html', {'order': order})

    # Get OAuth token
    auth_url = 'https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials'
    try:
        import requests
    except Exception:
        return HttpResponse('The "requests" package is required to perform MPESA requests. Install it or configure a simulator.', status=500)
    try:
        r = requests.get(auth_url, auth=(consumer_key, consumer_secret), timeout=10)
        r.raise_for_status()
    except Exception as e:
        return HttpResponse(f'Error obtaining token: {e}', status=500)
    token = r.json().get('access_token')

    # Prepare STK Push payload (Sandbox)
    timestamp = timezone.now().strftime('%Y%m%d%H%M%S')
    import base64
    password = base64.b64encode(f"{short_code}{passkey}{timestamp}".encode()).decode()
    amount = int(order.total)
    stk_url = 'https://sandbox.safaricom.co.ke/mpesa/stkpush/v1/processrequest'
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    payload = {
        "BusinessShortCode": short_code,
        "Password": password,
        "Timestamp": timestamp,
        "TransactionType": "CustomerPayBillOnline",
        "Amount": amount,
        "PartyA": request.user.profile.phone if request.user.is_authenticated and getattr(request.user, 'profile', None) and request.user.profile.phone else '254700000000',
        "PartyB": short_code,
        "PhoneNumber": request.user.profile.phone if request.user.is_authenticated and getattr(request.user, 'profile', None) and request.user.profile.phone else '254700000000',
        "CallBackURL": callback_url,
        "AccountReference": f"Order{order.id}",
        "TransactionDesc": f"Payment for order {order.id}"
    }
    try:
        resp = requests.post(stk_url, headers=headers, data=json.dumps(payload), timeout=10)
        resp.raise_for_status()
    except Exception as e:
        return HttpResponse(f'Error initiating STK Push: {e}', status=500)
    data = resp.json()
    # Store CheckoutRequestID to map callback
    checkout_req = data.get('CheckoutRequestID') or data.get('MerchantRequestID')
    if checkout_req:
        order.checkout_request_id = checkout_req
        order.status = 'pending_payment'
        order.save()
    return render(request, 'farmapp/mpesa_pending.html', {'order': order, 'response': data})


def mpesa_callback(request):
    # Daraja will POST JSON with payment result
    try:
        payload = json.loads(request.body.decode())
    except Exception:
        payload = {}
    # Try to extract CheckoutRequestID and result
    stk_callback = payload.get('Body', {}).get('stkCallback') if isinstance(payload.get('Body', {}), dict) else None
    if stk_callback:
        checkout_id = stk_callback.get('CheckoutRequestID')
        result_code = stk_callback.get('ResultCode')
        result_desc = stk_callback.get('ResultDesc')
        # find order
        order = Order.objects.filter(checkout_request_id=checkout_id).first()
        if order:
            if result_code == 0:
                # success: get MpesaReceiptNumber and update order
                callback_metadata = stk_callback.get('CallbackMetadata', {}).get('Item', [])
                receipt = None
                for item in callback_metadata:
                    if item.get('Name') == 'MpesaReceiptNumber':
                        receipt = item.get('Value')
                order.mpesa_receipt = receipt
                order.status = 'paid'
                order.paid_at = timezone.now()
                order.save()
                # decrement stock
                for item in order.items.all():
                    prod = item.product
                    prod.stock = max(0, prod.stock - item.quantity)
                    prod.save()
            else:
                order.status = 'canceled'
                order.save()
    return JsonResponse({'status': 'ok'})


def mpesa_simulate(request, order_id):
    """Development-only endpoint to simulate an MPESA callback for an order.
    Marks the order as paid, sets a fake receipt, and decrements stock.
    """
    try:
        order = Order.objects.get(id=order_id)
    except Order.DoesNotExist:
        return HttpResponse('Order not found', status=404)

    if request.method == 'POST':
        # Mark as paid
        order.mpesa_receipt = f"SIM-{order.id}-{int(timezone.now().timestamp())}"
        order.status = 'paid'
        order.paid_at = timezone.now()
        order.save()
        # decrement stock
        for item in order.items.all():
            prod = item.product
            prod.stock = max(0, prod.stock - item.quantity)
            prod.save()
        return render(request, 'farmapp/mpesa_success.html', {'order': order})

    # For GET, redirect back to pending page
    return redirect('mpesa_checkout', order_id=order.id)


# -------------------------------
# Order Management Views
# -------------------------------
@login_required(login_url='login')
def order_detail(request, order_id):
    """View order details"""
    order = get_object_or_404(Order, id=order_id)
    
    # Only allow user to view their own orders (or staff)
    if not request.user.is_staff and order.user != request.user:
        messages.error(request, 'You do not have permission to view this order.')
        return redirect('my_orders')
    
    return render(request, 'farmapp/order_detail.html', {'order': order})


@login_required(login_url='login')
def my_orders(request):
    """View all orders for logged-in user"""
    orders = Order.objects.filter(user=request.user).order_by('-created')
    return render(request, 'farmapp/my_orders.html', {'orders': orders})


@login_required(login_url='login')
def update_order_status(request, order_id):
    """Admin updates order status"""
    if not request.user.is_staff:
        messages.error(request, 'Only admin can update order status.')
        return redirect('homepage')
    
    order = get_object_or_404(Order, id=order_id)
    
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(Order.STATUS_CHOICES):
            old_status = order.status
            order.status = new_status
            
            # Handle stock deduction when confirming order
            if new_status == 'confirmed' and old_status == 'placed':
                for item in order.items.all():
                    prod = item.product
                    if prod.stock >= item.quantity:
                        prod.stock -= item.quantity
                        prod.save()
                    else:
                        messages.warning(request, f'Insufficient stock for {prod.name}. Available: {prod.stock}, Required: {item.quantity}')
                        return redirect('all_orders')
                        
            # Handle stock restoration when canceling
            elif new_status == 'canceled' and old_status in ['confirmed', 'processing', 'shipped']:
                for item in order.items.all():
                    prod = item.product
                    prod.stock += item.quantity
                    prod.save()
            
            # Set payment timestamp for paid status
            if new_status == 'paid' and not order.paid_at:
                order.paid_at = timezone.now()
                
            order.save()
            messages.success(request, f'Order #{order.id} status updated to {order.get_status_display()}')
        else:
            messages.error(request, 'Invalid status selected.')
    
    return redirect('all_orders')


@login_required(login_url='login')
def all_orders(request):
    """Admin view to see all orders"""
    if not request.user.is_staff:
        messages.error(request, 'Only admin can view all orders.')
        return redirect('homepage')
    
    orders = Order.objects.all().order_by('-created')
    return render(request, 'farmapp/all_orders.html', {'orders': orders})
