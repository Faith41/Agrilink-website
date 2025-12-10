import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
os.environ.setdefault('DJANGO_SETTINGS_MODULE','agrilinkproject.settings')
import django
django.setup()
from django.contrib.auth import get_user_model
from farmapp.models import UserProfile
User = get_user_model()
for u in User.objects.all():
    try:
        _ = u.profile
    except Exception:
        UserProfile.objects.create(user=u)
        print('Created profile for', u.username)
print('Done')
