# Plateau State Digital Scholarship Portal
 Plateau State Scholarship Board, digitizing the entire scholarship lifecycle from application to payment disbursement.

---

## Quick Start

### Prerequisites

- Python 3.10+
- pip

### Installation

```bash
# 1. Clone / extract the project
cd plateau_scholarship

# 2. Run the automated setup script
chmod +x setup.sh
./setup.sh

# 3. Start the development server
source scholarshipenv/bin/activate or scholarshipenv\Scripts\activate
python manage.py runserver
```

Open http://127.0.0.1:8000 in your browser.

### Default Credentials (after setup)

| Role     | Email                         | Password    |
|----------|-------------------------------|-------------|
| Admin    | (create via superuser)         |  |
| Reviewer | (create via Django admin)     |             |
| Student  | (register via the portal)     |             |

### Load Demo Data

```bash
python manage.py seed_demo
```



---



## User Roles

| Role       | Access                                                       |
|------------|--------------------------------------------------------------|
| Applicant  | Register, build profile, browse scholarships, apply, track  |
| Admin      | Manage scholarships, review/approve/reject apps, payments   |
| Reviewer   | Score assigned applications and leave recommendations        |

---

## Tech Stack

| Layer     | Technology                          |
|-----------|-------------------------------------|
| Backend   | Python 3.10+, Django 5.0            |
| Frontend  | HTML5, Tailwind CSS (CDN), Vanilla JS |
| Database  | SQLite (dev) / easily swap to PostgreSQL |
| Auth      | Django Auth (custom AbstractUser)   |
| Forms     | Django Forms, django-crispy-forms   |
| Files     | Django FileField, PDF validation    |
| Admin     | Django Admin (customized)           |

---



## Email Configuration

Update `.env` with your SMTP credentials:

```env
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your@gmail.com
EMAIL_HOST_PASSWORD=your_app_password
EMAIL_USE_TLS=True
```

For Gmail, use an **App Password** (not your account password).

---

## Database Migration to PostgreSQL (Production)

1. Install psycopg2: `pip install psycopg2-binary`
2. Update `settings.py`:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'plateau_db',
        'USER': 'your_user',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

3. Run: `python manage.py migrate`

---

## Admin Panel

Access the Django admin at `/admin/` with superuser credentials.

Features:
- Manage all users and roles
- Create and edit scholarships
- View and filter applications
- Monitor awards and payments

---



