# SmartCart AI

SmartCart AI is a Django-rendered shopping assistant. The current application is
served by Django views and templates; the retained React/Vite files are not used
by `manage.py runserver` and remain in the workspace as design/source references.

## Run locally

In PowerShell from the project folder:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_products
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/`. If Python is not installed yet, install Python
3.12 or newer first, then create the local environment with
`py -m venv .venv`.

The SQLite database is `db.sqlite3`. Initial migrations add the shopping-list
categories, a starter budget, and sample list items. The repeatable
`seed_products` command creates the catalog categories and 39 sample products.
Product photos use public Unsplash image URLs with a local fallback image.
Prices throughout the Django app are displayed in Indian rupees (₹). The Django
admin is available at `/admin/` after creating a staff user. Create accounts
with `python manage.py createsuperuser` or through Django admin; there is no
public registration or password-reset flow yet. Sign in at `/accounts/login/`.

Authentication uses Django's built-in users and sessions. Shopping lists,
carts, budgets, progress, and analytics are private to the signed-in user;
product categories and the product catalog remain global. The ownership
migration assigns existing shopping records to the unique `darvin` account.
If a database has existing non-default shopping data but no unambiguous
`darvin` account, the migration stops without changing ownership so an
administrator can resolve the owner before retrying.

## Project layout

- `smartcart/` — Django settings and project-level URL routing.
- `shopping/` — models, validated forms, views, routes, admin, migrations,
  product seeding command, and tests.
- `templates/` — shared layout, dialogs, and Django-rendered pages.
- `static/shopping/` — reused dashboard CSS, responsive overrides, brand assets,
  store and login styles, image fallbacks, and vanilla JavaScript.

Shopping mutations use POST forms with Django CSRF tokens. To use a non-local
deployment, set `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`, and `DEBUG=False`
in the deployment environment.

## Verify

```powershell
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
```
