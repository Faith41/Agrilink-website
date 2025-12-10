# MPESA (Safaricom Daraja) Setup — AgriLink

This document explains how to enable Daraja STK Push integration for your AgriLink Django project.

Important: This is for development and sandbox testing first. For production you must secure credentials, enable HTTPS, and validate callbacks.

Prerequisites
- Python virtualenv activated (project has `myvenv`).
- Network access to Safaricom sandbox from your machine (for OAuth/STK Push calls).
- A publicly reachable HTTPS callback URL for production (use `ngrok` or similar for local testing).

1) Install `requests` in the project's virtual environment
- Windows PowerShell (from project root):

```powershell
.# Activate the venv
.\myvenv\Scripts\Activate.ps1
# Then install
pip install requests
```

Or install globally in the environment you run Django with:

```powershell
\path\to\python -m pip install requests
```

2) Required environment variables
Set these in your environment (PowerShell example):

```powershell
$env:MPESA_CONSUMER_KEY = "<your_consumer_key>"
$env:MPESA_CONSUMER_SECRET = "<your_consumer_secret>"
$env:MPESA_SHORTCODE = "<your_business_shortcode>"   # e.g. 174379 for sandbox
$env:MPESA_PASSKEY = "<your_passkey>"
```

To persist across sessions on Windows, use `setx` (note: `setx` affects new terminals):

```powershell
setx MPESA_CONSUMER_KEY "<your_consumer_key>"
setx MPESA_CONSUMER_SECRET "<your_consumer_secret>"
setx MPESA_SHORTCODE "174379"
setx MPESA_PASSKEY "<your_passkey>"
```

3) Callback URL (important)
- Daraja will POST payment results to the `CallBackURL` you provide. For local development use `ngrok` to expose `http://127.0.0.1:8000` at a public HTTPS URL. Example:

```powershell
ngrok http 8000
```

- Use the HTTPS ngrok URL as the base when calling `mpesa_checkout` (the code uses `request.build_absolute_uri('/payments/mpesa/callback/')`).

4) How to test (sandbox flow)
- Start the Django dev server: `python manage.py runserver`
- Create an order via the website (cart → checkout) or with `scripts/create_test_order.py`.
- Visit the MPESA pending page (or `mpesa_checkout` view). The app will attempt to obtain a token and initiate STK Push.
- For sandbox STK Push, use the Safaricom test phone numbers and follow sandbox docs.

5) Development simulator (no credentials required)
- The project already includes a development simulator endpoint at:
  - `/payments/mpesa/simulate/<order_id>/` (POST) — or use the "Simulate Payment" button on the `mpesa_pending` page.
- Use the simulator to mark orders paid and decrement stock for demo purposes.

6) Security & Production
- Never commit or store consumer secret or passkey in source control.
- Serve the callback over HTTPS from a trusted host.
- Validate incoming callbacks (signatures or other verification) before marking orders as paid.
- Implement idempotency for callbacks.

7) Troubleshooting
- If `requests` import fails, install it in the same Python interpreter used to run Django.
- If you get OAuth errors, verify credentials and that you are calling the correct sandbox/production endpoints.

8) Useful references
- Safaricom Daraja docs: https://developer.safaricom.co.ke/


If you want, I can:
- Attempt to install `requests` into `myvenv` now.
- Run a setup-check script to verify env vars and `requests` availability.
