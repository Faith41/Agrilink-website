"""Development utility: simulate an MPESA callback for the latest pending order.

Usage:
  python scripts\simulate_mpesa.py [ORDER_ID]

If ORDER_ID is omitted, the script will pick the most recent Order with status 'pending_payment'.

This script is intended for development only and will only run when DEBUG=True.
"""
import os
import sys
from pathlib import Path

# Ensure working dir is project root
BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'agrilinkproject.settings')
import django
django.setup()

from django.conf import settings
from django.utils import timezone
from farmapp.models import Order


def simulate(order_id=None):
    if not getattr(settings, 'DEBUG', False):
        print('This simulation should only run in DEBUG mode. Aborting.')
        return 2

    if order_id:
        try:
            order = Order.objects.get(id=order_id)
        except Order.DoesNotExist:
            print(f'Order id={order_id} not found')
            return 3
    else:
        order = Order.objects.filter(status='pending_payment').order_by('-id').first()
        if not order:
            print('No pending_payment order found')
            return 4

    print(f'Found order id={order.id} status={order.status} total={order.total}')

    # Simulate callback: mark as paid and decrement stock
    receipt = f"SIM-{order.id}-{int(timezone.now().timestamp())}"
    order.mpesa_receipt = receipt
    order.status = 'paid'
    order.paid_at = timezone.now()
    order.save()

    for item in order.items.all():
        prod = item.product
        old_stock = prod.stock
        prod.stock = max(0, prod.stock - item.quantity)
        prod.save()
        print(f'Product {prod.id} "{prod.name}": stock {old_stock} -> {prod.stock}')

    print(f'Order {order.id} marked as paid with receipt {receipt}')
    return 0


if __name__ == '__main__':
    arg = None
    if len(sys.argv) > 1:
        try:
            arg = int(sys.argv[1])
        except ValueError:
            print('ORDER_ID must be an integer')
            sys.exit(1)
    code = simulate(arg)
    sys.exit(code)
