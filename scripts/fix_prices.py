import os
import sys
import django
from decimal import Decimal
import re

# ensure project root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'agrilinkproject.settings')
django.setup()

from farmapp.models import Product

pattern = re.compile(r"[0-9]+(?:\.[0-9]+)?")

# Read raw values directly from sqlite to avoid Django converters failing
import sqlite3
db_path = os.path.join(os.path.dirname(__file__), '..', 'db.sqlite3')
conn = sqlite3.connect(db_path)
cur = conn.cursor()
cur.execute("SELECT id, price FROM farmapp_product")
rows = cur.fetchall()
for rid, raw in rows:
    print('Row:', rid, repr(raw), type(raw))
    if raw is None:
        continue
    if isinstance(raw, (float, int, Decimal)):
        continue
    if isinstance(raw, str):
        m = pattern.search(raw.replace(',', ''))
        if m:
            val = Decimal(m.group(0)).quantize(Decimal('0.01'))
            # Update using ORM without fetching price values
            Product.objects.filter(id=rid).update(price=val)
            print('Updated id', rid, 'to', val)
        else:
            print('Could not parse:', raw)

conn.close()
print('Done')
