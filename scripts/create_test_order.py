"""Create a test order with status 'pending_payment' using the first available product.

Usage: python scripts\create_test_order.py [product_id]
If product_id is omitted, the script uses the first product in the DB.
"""
import os
import sys
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'agrilinkproject.settings')
import django
django.setup()

from farmapp.models import Product, Order, OrderItem
from django.utils import timezone


def create(product_id=None):
    prod = None
    if product_id:
        try:
            prod = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            print(f'Product id={product_id} not found')
            return 2
    else:
        prod = Product.objects.filter().order_by('id').first()
        if not prod:
            print('No product found in DB; add sample products first')
            return 3

    order = Order.objects.create(user=None, status='pending_payment', total=0)
    qty = 1
    OrderItem.objects.create(order=order, product=prod, quantity=qty, price=prod.price)
    order.total = prod.price * qty
    order.save()
    print(f'Created order id={order.id} product={prod.name} qty={qty} total={order.total}')
    return 0


if __name__ == '__main__':
    pid = None
    if len(sys.argv) > 1:
        try:
            pid = int(sys.argv[1])
        except ValueError:
            print('product_id must be an integer')
            sys.exit(1)
    code = create(pid)
    sys.exit(code)
