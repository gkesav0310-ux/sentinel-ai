# Sentinel AI — Intelligent Ceramic Commerce

Sentinel AI is a Streamlit-based ceramic shopping and customer-support platform.

## Features

- Customer registration and sign-in
- Ceramic catalogue with category filtering, search, product photography and AED pricing
- Shopping cart with quantity and stock checks
- Demo online payment and cash-on-delivery order placement
- Customer order history, private order tracking and refund-review requests
- Customer profile management
- AI shopping assistant powered by Groq
- Staff portal for analytics, orders, inventory, refunds and risk investigations
- PostgreSQL persistence through Supabase or another PostgreSQL provider

## Local setup

1. Use Python 3.11.
2. Create and activate a virtual environment.
3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Copy `.env.example` to `.env` and fill in the required values.
5. Start the application:

   ```bash
   streamlit run app.py
   ```

The application initializes its commerce tables and seeds the ceramic catalogue. Existing seeded product rows are updated with proper display names and image URLs where the old values were placeholders or empty.

## Streamlit Community Cloud deployment

Deploy the repository with `app.py` as the main file.

Add the following to **App Settings → Secrets**:

```toml
DATABASE_URL = "your-postgresql-connection-string"
GROQ_API_KEY = "your-groq-api-key"

# Optional first administrator bootstrap:
ADMIN_NAME = "Sentinel Administrator"
ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "use-a-long-unique-password"
```

The first administrator is created only when the database has no ADMIN account. Existing administrators are not reset or replaced. Remove the optional admin secrets after the first administrator has been created.

## Important payment note

`DEMO_ONLINE` is a simulated payment state. It does not connect to a real payment gateway or process card details. Cash on delivery is recorded as pending payment. Do not represent the demo payment as a real financial transaction.

## Security and deployment files

- Never commit `.env`, Streamlit secrets, database backups, local SQLite files, or Git history into a deployment archive.
- Use a private repository for source code and keep production credentials in Streamlit Secrets.
- Customer order lookups are scoped to the authenticated customer.
