# Project Structure

## Root Configuration

- `manage.py` - Django management script
- `requirements.txt` - Python dependencies
- `db.sqlite3` - SQLite database file
- `.env.example` - Template for environment variables
- `add_sample_products.py` - Script to populate sample products

## Main Django Project: `agrilinkproject/`

Django project configuration folder:
- `settings.py` - Project settings (database, static files, apps)
- `urls.py` - Root URL configuration
- `wsgi.py` / `asgi.py` - WSGI/ASGI entry points

## Main App: `farmapp/`

Primary Django application containing all business logic:

### Core Files
- `models.py` - Data models (Product, UserProfile, Order, OrderItem)
- `views.py` - View functions (homepage, cart, checkout, M-PESA)
- `urls.py` - URL routing for farmapp
- `forms.py` - Django forms (ProductForm)
- `decorators.py` - Custom decorators (farmer_required)
- `admin.py` - Django admin configuration

### Templates: `farmapp/templates/farmapp/`
- `base.html` - Base template with common layout
- `home.html` - Product listing with search/filter
- `add_product.html` - Product creation form
- `cart.html` - Shopping cart view
- `contact.html` - Contact page
- `mpesa_*.html` - M-PESA payment flow templates

### Static Assets: `farmapp/static/farmapp/`
- `css/style.css` - Stylesheet
- `js/script.js` - JavaScript
- `images/` - Product placeholder images

### Migrations: `farmapp/migrations/`
Database migration files tracking schema changes.

## Media Files: `media/`

User-uploaded content:
- `products/` - Product images uploaded by farmers

## Utility Scripts: `scripts/`

Helper scripts for development and testing:
- `check_backend.py` - Verify backend functionality
- `check_mpesa_setup.py` - Validate M-PESA configuration
- `create_test_order.py` - Generate test orders
- `simulate_mpesa.py` - Simulate M-PESA payments
- `fix_prices.py` / `inspect_prices.py` - Price data utilities
- `list_orders.py` - Display orders
- `create_missing_profiles.py` - Fix missing user profiles
- `set_admin_farmer.py` - Set admin user as farmer
- `run_crud_test.py` - Test CRUD operations
- `verify_frontend_after_add.py` - Verify product display

## Documentation: `docs/`

- `MPESA_SETUP.md` - M-PESA integration guide

## Virtual Environment: `myvenv/`

Python virtual environment (not tracked in version control).

## Conventions

- **URL naming**: Use underscores (e.g., `add_product`, `view_cart`)
- **Template location**: App-specific templates in `farmapp/templates/farmapp/`
- **Static files**: Namespaced under `farmapp/static/farmapp/`
- **Currency**: Kenyan Shillings (Ksh) - use `price_display` property
- **Image fallback**: Static images used when uploaded images missing
- **Decimal precision**: 2 decimal places for prices, 10 for order totals
