# Technology Stack

## Framework & Language

- **Django 5.2** - Python web framework
- **Python 3.x** - Primary language
- **SQLite** - Development database

## Key Dependencies

- `Django>=5.2` - Web framework
- `Pillow` - Image processing for product photos
- `requests` - HTTP library for M-PESA API calls
- `python-dotenv` - Environment variable management
- `sqlparse` - SQL formatting

## Architecture

- **Monolithic Django app** with single app `farmapp`
- **Session-based cart** - Shopping cart stored in Django sessions
- **Signal-based profile creation** - Auto-creates UserProfile on user registration
- **Decorator-based permissions** - `@farmer_required` for farmer-only views

## Common Commands

### Development Server
```bash
python manage.py runserver
```

### Database Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### Create Superuser
```bash
python manage.py createsuperuser
```

### Run Scripts
```bash
python scripts/<script_name>.py
```

### Virtual Environment (Windows)
```powershell
.\myvenv\Scripts\Activate.ps1
```

## Environment Variables

Required for M-PESA integration (optional for development):
- `MPESA_CONSUMER_KEY`
- `MPESA_CONSUMER_SECRET`
- `MPESA_SHORTCODE`
- `MPESA_PASSKEY`

Use `.env` file in project root (loaded via python-dotenv).

## Payment Integration

- **Safaricom Daraja API** - M-PESA STK Push for payments
- **Sandbox mode** for testing
- **Development simulator** available at `/payments/mpesa/simulate/<order_id>/`
- See `docs/MPESA_SETUP.md` for configuration details
