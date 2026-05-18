# BizApp Central

**The Play Store for Business Systems. Find. Compare. Run your business.**

BizApp Central is a marketplace where business owners discover, compare, and subscribe to business software systems — POS, restaurant booking, inventory management, accounting, CRM, and more.

Think Google Play Store, but specifically for business operating systems in Kenya and beyond.

---

##  Vision

We are building the go-to destination for business software discovery. Starting with a curated collection of high-quality systems, we will eventually open the platform to any vendor who wants to list their app.

**Phase 1 (Now):** A directory/marketplace where I manually add apps via Django admin. Customers can browse, filter by category, see screenshots, and contact vendors.

**Phase 2 (Next):** Vendor dashboard, payments (MPesa/Stripe), user accounts, and reviews.

**Phase 3 (Future):** Full marketplace with subscriptions, automated payouts to vendors, and API for vendors to manage listings.

---

##  What's Inside (Phase 1 MVP)

| Feature | Status |
|---------|--------|
| Landing page with hero and featured apps |  Built |
| Browse all apps (grid view) |  Built |
| Filter by category (POS, Restaurant, Inventory, Booking, Accounting, CRM) |  Built |
| Search by app name or description |  Built |
| App detail page (screenshots, description, price, demo link, vendor info) |  Built |
| Django admin for me to add/manage apps |  Built |
| Contact form |  Built |
| Mobile-responsive design (Tailwind CSS) |  Built |

**Not in Phase 1 (coming later):**
- User accounts / login
- Real payments (Stripe/MPesa)
- Vendor dashboard
- Reviews and ratings
- Shopping cart

---

##  Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Django 4.2 (Python) |
| Database | SQLite (default, can switch to PostgreSQL later) |
| Frontend | Tailwind CSS + Django Templates |
| Images | Django ImageField (cloudinary) |
| Deployment | Ready for Render.com / PythonAnywhere |

---

##  Project Structure

```

BizApp_Central/
├── manage.py
├── requirements.txt
├── bizapp_central/ # Project settings
│ ├── settings.py
│ ├── urls.py
│ └── wsgi.py
├── apps/ # Main app for the store
│ ├── models.py # Category, VendorApp, Screenshot
│ ├── views.py # Home, list, detail, contact
│ ├── urls.py
│ ├── admin.py # Admin configuration
│ ├── templates/apps/ # All HTML templates
│ └── fixtures/ # Initial category data
├── static/ # CSS, JS, images
├── media/ # Uploaded screenshots
└── README.md # This file

```

---

##  Getting Started (Local Development)

### Prerequisites

- Python 3.10 or higher
- pip (Python package manager)
- Git

### Step 1: Clone the Repository


git clone https://github.com/tofina41-chux/BizApp_Central.git

cd BizApp_Central

---

## Step 2: Create Virtual Environment
Windows:

bash
python -m venv venv
venv\Scripts\activate
Mac/Linux:

bash
python3 -m venv venv
source venv/bin/activate
---

## Step 3: Install Dependencies
bash
pip install -r requirements.txt
---

## Step 4: Run Migrations
bash
python manage.py migrate
---

## Step 5: Load Initial Categories
bash
python manage.py loaddata initial_categories.json
---

## Step 6: Create Superuser (Admin Access)
bash
python manage.py createsuperuser
Follow the prompts to create username, email, and password.
---

## Step 7: Run Development Server
bash
python manage.py runserver
---

### Adding Your First App (Via Django Admin)
Log in to admin: http://127.0.0.1:8000/admin

Click "Vendor apps" → "Add Vendor App"

Fill in the details:

Name: OrderNa

Slug: orderna

Category: Restaurant

Short description: Digital menu + table booking + WhatsApp orders for Kenyan restaurants

Full description: (detailed description of features)

Price KES: 500

Vendor name: Your Name

Vendor email: your@email.com

Demo link: (your demo URL later)

Is featured: Check this box to show on homepage

Upload screenshots in the "Screenshots" section (inline form)

Click "Save"

Your app now appears on the homepage and apps listing page.

### Adding Your Friends' Apps
Same process as above. Each friend's app gets its own:

Name and slug

Category

Description

Price (they decide)

Screenshots

Demo link

You can add as many as you want. They will appear automatically.

### Design Principles
Mobile-first: Most Kenyan business owners use phones. The site must work perfectly on small screens.

Fast: Simple queries, no heavy JavaScript (for MVP).

Clear pricing: Every app shows monthly price in KES. No "contact us" hidden pricing.

Trust signals: Vendor name and email visible. Screenshots required.

### Initial Categories (Pre-loaded)
```
|Category      |	Slug       | Description |
---------------+-------------+---------------
|Point of Sale |	pos	       |	POS systems for retail, restaurants, and more |
|Restaurant  	 | restaurant	 |	Booking, digital menus, table management      |
|Inventory	   | inventory	 |	Stock tracking, purchase orders, suppliers    |
|Booking	     | booking	   |	Appointments, reservations, scheduling        |
|Accounting	   | accounting	 |	Invoicing, expenses, financial reports        |
|CRM	         | crm	       |	Customer management, leads, sales tracking    | 

```

### Deployment (Render.com Free Tier)
Push your code to GitHub

Create a new Web Service on Render.com

Connect your GitHub repository

Use these settings:

Build Command: pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate

Start Command: gunicorn bizapp_central.wsgi:application

Add environment variables (if needed):

SECRET_KEY (generate a new one)

DEBUG=False

Deploy

Note: For media files (screenshots), you'll need Cloudinary or AWS S3. For MVP, you can skip media or host on Render's disk (files will be lost on redeploy — upgrade later).

### Environment Variables (For Production)

For local development, (Django uses default settings).

### Contributing (For Friends Who Want to List Apps)
Currently, I (the platform owner) add all apps manually via Django admin. If you have a business system you want to list:

Email me at: cwafula2026@gmail.com

Provide:

App name

Category

Description (short + full)

Monthly price in KES

Screenshots (2-3 images)

Demo link (if available)

Your name and email as vendor

Once reviewed, your app will appear on BizApp Central.

Commission: For now, we're just listing apps to prove demand. No payments or commissions yet (Phase 1). When we add payments (Phase 2), we will agree on a commission structure (e.g., 10-20%).

## License
This project is proprietary. All rights reserved.

### Remember: The Bigger Vision
BizApp Central is not just a directory. It is a playstore for business systems.

Phase 1 (Now): Directory + admin-managed listings

Phase 2 (Next 3 months): Vendor dashboard, user accounts, payments

Phase 3 (6 months): Full marketplace with subscriptions, payouts, API

OrderNa (restaurant booking system) is just the first app. It belongs to me (the platform owner). My friends will add their apps. Eventually, anyone can list.

The store comes first. The apps come second. The ecosystem comes third.

### Troubleshooting
|Problem	| Solution |
|No module named 'PIL'	| Run pip install pillow |
|Static files not loading | 	Run python manage.py collectstatic |
|Migrations not working | 	Delete db.sqlite3 and apps/migrations/ (except __init__.py), then python manage.py makemigrations apps and python manage.py migrate|
|Screenshots not showing	| Check that MEDIA_URL and MEDIA_ROOT are set correctly in settings.py |
|Admin looks ugly |	That's fine for MVP — we'll style later |

### Contact
Founder: Wafula
Email: cwafula2026@gmail.com
GitHub: https://github.com/tofina41-chux/BizApp_Central

### Status
Project initialized

Django setup complete

Models created (Category, VendorApp, Screenshot)

Admin configured

Templates built (home, list, detail, base)

Search and filter working

Contact form working

Initial categories loaded

Ready for first app (OrderNa)

Next milestone: Add OrderNa as first app. Invite friends to submit their apps. Deploy to Render.com.

Built with Django, Tailwind CSS, and a lot of Kenyan coffee. 
