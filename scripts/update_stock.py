#!/usr/bin/env python
"""
Script to update stock for products that have zero stock
"""
import os
import sys
import django

# Add the project root to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'agrilinkproject.settings')
django.setup()

from farmapp.models import Product
import random

def update_stock():
    """Update stock for products with zero stock"""
    products = Product.objects.filter(stock=0)
    
    if not products.exists():
        print("All products already have stock!")
        return
    
    print(f"Updating stock for {products.count()} products...")
    
    for product in products:
        # Set random stock between 5 and 50
        new_stock = random.randint(5, 50)
        product.stock = new_stock
        product.save()
        print(f"Updated {product.name}: {new_stock} units")
    
    print("Stock update completed!")

if __name__ == '__main__':
    update_stock()