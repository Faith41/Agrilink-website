#!/usr/bin/env python
"""
Script to add sample products to the database.
Run from the project root: python add_sample_products.py
"""
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'agrilinkproject.settings')
django.setup()

from farmapp.models import Product

# Sample products data
sample_products = [
    {
        'name': 'Bananas',
        'description': 'Sweet and ripe bananas, perfect for your daily nutrition.',
        'price': '₹50',
        'category': 'Fruits',
        'image': 'products/bananas.jpg'
    },
    {
        'name': 'Strawberries',
        'description': 'Fresh farm strawberries, packed with vitamin C and antioxidants.',
        'price': '₹150',
        'category': 'Fruits',
        'image': 'products/strawberries.jpg'
    },
    {
        'name': 'Carrots',
        'description': 'Crisp and orange carrots, rich in beta-carotene.',
        'price': '₹30',
        'category': 'Vegetables',
        'image': 'products/carrots.jpg'
    },
    {
        'name': 'Kales',
        'description': 'Healthy leafy greens, excellent source of iron and vitamins.',
        'price': '₹80',
        'category': 'Vegetables',
        'image': 'products/kales.jpg'
    },
    {
        'name': 'Onions',
        'description': 'Fresh onions for cooking, adds great flavor to any dish.',
        'price': '₹40',
        'category': 'Vegetables',
        'image': 'products/onions.jpg'
    },
    {
        'name': 'Tomatoes',
        'description': 'Ripe red tomatoes, perfect for salads and cooking.',
        'price': '₹60',
        'category': 'Vegetables',
        'image': 'products/tomatoes.jpg'
    },
    {
        'name': 'Fresh Milk',
        'description': 'Fresh milk – pure and organic from our trusted farms.',
        'price': '₹45',
        'category': 'Dairy',
        'image': 'products/milk.jpg'
    },
    {
        'name': 'Eggs',
        'description': 'Farm fresh eggs, high in protein and nutrients.',
        'price': '₹70',
        'category': 'Dairy',
        'image': 'products/eggs.jpg'
    },
    {
        'name': 'Avocados',
        'description': 'Creamy avocados rich in healthy fats and minerals.',
        'price': '₹120',
        'category': 'Fruits',
        'image': 'products/avocados.jpg'
    },
]

# Create products
created_count = 0
for product_data in sample_products:
    product, created = Product.objects.get_or_create(
        name=product_data['name'],
        defaults={
            'description': product_data['description'],
            'price': product_data['price'],
            'category': product_data['category'],
            'image': product_data['image'],
        }
    )
    if created:
        print(f"✓ Created: {product.name}")
        created_count += 1
    else:
        print(f"→ Already exists: {product.name}")

print(f"\n✓ Successfully created {created_count} products!")
print(f"Total products in database: {Product.objects.count()}")
