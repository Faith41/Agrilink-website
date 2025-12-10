"""Checks MPESA/Daraja readiness: verifies `requests` import and required env vars.

Usage: python scripts\check_mpesa_setup.py
"""
import os
import sys
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'agrilinkproject.settings')
import django
django.setup()

from django.conf import settings

required = ['MPESA_CONSUMER_KEY', 'MPESA_CONSUMER_SECRET', 'MPESA_SHORTCODE', 'MPESA_PASSKEY']

print('DEBUG:', getattr(settings, 'DEBUG', False))

# Check requests availability
try:
    import requests
    print('requests: available (version', requests.__version__ + ')')
except Exception as e:
    print('requests: MISSING - import failed (install with pip in your venv)')

# Check env vars
missing = []
for k in required:
    if not os.environ.get(k):
        missing.append(k)
if missing:
    print('Missing environment variables:', ', '.join(missing))
else:
    print('All required MPESA environment variables present.')

# Optional: print callback example URL (but do not call network)
print('\nExample callback path used by mpesa_checkout: /payments/mpesa/callback/')
print('Ensure this is reachable from Safaricom or use ngrok to expose your local server over HTTPS.')

print('\nNext steps:')
print('- If `requests` is missing: activate venv and run `pip install requests`')
print('- Set the required env vars in PowerShell:')
print('  $env:MPESA_CONSUMER_KEY = "<key>"')
print('  $env:MPESA_CONSUMER_SECRET = "<secret>"')
print('  $env:MPESA_SHORTCODE = "174379"')
print('  $env:MPESA_PASSKEY = "<passkey>"')
