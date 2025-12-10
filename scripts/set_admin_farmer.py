import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
os.environ.setdefault('DJANGO_SETTINGS_MODULE','agrilinkproject.settings')
import django
django.setup()
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
User = get_user_model()
try:
    u = User.objects.get(username='admin')
    u.profile.role = 'farmer'
    u.profile.save()
    g = Group.objects.get(name='Farmer')
    u.groups.add(g)
    print('Updated admin role to', u.profile.role, 'Groups:', list(u.groups.values_list('name', flat=True)))
except User.DoesNotExist:
    print('admin user not found')
