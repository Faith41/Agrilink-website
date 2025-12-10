import os
import sys
from decimal import Decimal

# Ensure project root on path and settings configured
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'agrilinkproject.settings')

import django
django.setup()

from farmapp.models import Product
from django.test import Client

print('Starting CRUD test')
# Create
p = Product.objects.create(name='CRUD Test', description='Test desc', price=Decimal('9.99'), category='Fruits')
print('CREATED', p.id, p.name, p.price)
# Read
q = Product.objects.get(id=p.id)
print('READ', q.id, q.name, q.price)
# Update
Product.objects.filter(id=p.id).update(price=Decimal('19.95'))
r = Product.objects.get(id=p.id)
print('UPDATED', r.id, r.price)
# Delete
Product.objects.filter(id=p.id).delete()
print('DELETED_EXISTS', Product.objects.filter(id=p.id).exists())
# Test homepage rendering
c = Client()
resp = c.get('/')
print('HOMEPAGE_STATUS', resp.status_code)
print('Done')
