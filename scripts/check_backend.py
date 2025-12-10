import os
import sys
import urllib.request
from urllib.error import URLError, HTTPError

# Setup Django environment
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'agrilinkproject.settings')
import django
django.setup()

from farmapp.models import Product
from django.contrib.auth import get_user_model
from django.conf import settings

print('=== PRODUCTS ===')
print('Total products:', Product.objects.count())
print('Names:', list(Product.objects.values_list('name', flat=True)))

print('\n=== SUPERUSERS ===')
User = get_user_model()
print('Superusers:', list(User.objects.filter(is_superuser=True).values_list('username', flat=True)))

print('\n=== SETTINGS ===')
print('ALLOWED_HOSTS =', settings.ALLOWED_HOSTS)
print('STATIC_URL =', settings.STATIC_URL)
print('STATICFILES_DIRS =', getattr(settings, 'STATICFILES_DIRS', None))
print('MEDIA_URL =', getattr(settings, 'MEDIA_URL', None))
print('MEDIA_ROOT =', getattr(settings, 'MEDIA_ROOT', None))

print('\n=== HOMEPAGE REQUEST ===')
url = 'http://127.0.0.1:8000/'
try:
    with urllib.request.urlopen(url, timeout=5) as resp:
        print('Status:', resp.status)
        data = resp.read(200)
        print('Body preview:', data.decode(errors='ignore'))
except HTTPError as e:
    print('HTTPError:', e.code, e.reason)
except URLError as e:
    print('URLError:', e.reason)
except Exception as e:
    print('Error requesting homepage:', e)
