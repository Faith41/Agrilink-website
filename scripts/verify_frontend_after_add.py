import os
import sys
from decimal import Decimal
import django

# Setup Django environment
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'agrilinkproject.settings')
django.setup()

from farmapp.models import Product
from django.test import Client
from django.utils import timezone

# Create a unique product name
now = timezone.now().strftime('%Y%m%d%H%M%S')
name = f'FrontendCheck-{now}'
price = Decimal('123.45')

# Create product (no image)
p = Product.objects.create(name=name, description='Test product for frontend check', price=price, category='Fruits')
print('Created product:', p.id, p.name, p.price)

# Request homepage via test client
c = Client()
resp = c.get('/')
print('Homepage status code:', resp.status_code)
content = resp.content.decode(errors='ignore')
# Check presence
found_name = name in content
found_price = f'Ksh {price:,.2f}' in content
print('Found name on homepage:', found_name)
print('Found price on homepage:', found_price)

# Cleanup: delete the test product
p.delete()
print('Deleted test product:', not Product.objects.filter(name=name).exists())

# Exit with status indicative of success
if resp.status_code == 200 and found_name and found_price:
    print('\nRESULT: Frontend updated correctly')
else:
    print('\nRESULT: Frontend did NOT show the new product or price as expected')
