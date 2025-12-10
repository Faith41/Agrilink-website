"""List recent orders and their statuses for debugging/demo."""
import os
import sys
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'agrilinkproject.settings')
import django
django.setup()

from farmapp.models import Order

orders = Order.objects.all().order_by('-id')[:20]
if not orders:
    print('No orders found')
    sys.exit(0)

for o in orders:
    items = ', '.join([f"{it.product.name}x{it.quantity}" for it in o.items.all()])
    print(f"Order {o.id}: status={o.status} total={o.total} items=[{items}] checkout_req={o.checkout_request_id} mpesa={o.mpesa_receipt}")
