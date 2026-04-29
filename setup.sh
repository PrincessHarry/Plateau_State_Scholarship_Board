#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────
#  Plateau State Digital Scholarship Portal — Setup Script
# ─────────────────────────────────────────────────────────────
set -e

echo ""
echo "╔════════════════════════════════════════════════════════╗"
echo "║   Plateau State Digital Scholarship Portal Setup       ║"
echo "╚════════════════════════════════════════════════════════╝"
echo ""

# 1. Python version check
python3 --version || { echo "ERROR: Python 3 not found. Install Python 3.10+"; exit 1; }

# 2. Create virtual environment
echo "→ Creating virtual environment..."
python3 -m venv scholarshipenv
source scholarshipenv/bin/activate

# 3. Upgrade pip
pip install --upgrade pip --quiet

# 4. Install requirements
echo "→ Installing dependencies..."
pip install -r requirements.txt

# 5. Run migrations
echo "→ Running database migrations..."
python manage.py makemigrations accounts scholarships applications reviews awards
python manage.py migrate

# 6. Create superuser
echo ""
echo "→ Creating admin superuser..."
echo ""
python manage.py shell -c "
from apps.accounts.models import CustomUser
if not CustomUser.objects.filter(email='admin@plateau.gov.ng').exists():
    u = CustomUser.objects.create_superuser(
        username='admin@plateau.gov.ng',
        email='admin@plateau.gov.ng',
        password='admin1234',
        first_name='Admin',
        last_name='User',
        role='admin'
    )
    print('✓ Superuser created: admin@plateau.gov.ng / admin1234')
else:
    print('✓ Superuser already exists')
"

# 7. Collect static files
echo "→ Collecting static files..."
python manage.py collectstatic --no-input --clear 2>/dev/null || true

# 8. Load sample data (optional)
echo ""
echo "→ Loading sample scholarship data..."
python manage.py shell -c "
from django.utils import timezone
from datetime import date, timedelta
from apps.accounts.models import CustomUser
from apps.scholarships.models import Scholarship

admin = CustomUser.objects.filter(role='admin').first()
if admin and Scholarship.objects.count() == 0:
    scholarships = [
        dict(title='Plateau State Excellence Scholarship', description='For outstanding undergraduate students from Plateau State with excellent academic records. This scholarship supports students pursuing degrees in any accredited Nigerian university and is open to all eligible Plateau State students.', scholarship_type='undergraduate', amount=15000, slots=0, status='open', min_cgpa=3.5, application_start_date=date.today(), application_deadline=date.today() + timedelta(days=60)),
        dict(title='STEM Future Leaders Award', description='Specifically for students studying Science, Technology, Engineering, and Mathematics disciplines. Aimed at building the next generation of technical innovators from Plateau State.', scholarship_type='undergraduate', amount=200000, slots=25, status='open', min_cgpa=3.0, application_start_date=date.today(), application_deadline=date.today() + timedelta(days=45)),
        dict(title='Postgraduate Research Grant', description='Supporting Plateau indigenes pursuing postgraduate studies and research at any Nigerian university. Priority given to research in areas relevant to Plateau State development.', scholarship_type='postgraduate', amount=350000, slots=10, status='open', min_cgpa=4.0, application_start_date=date.today(), application_deadline=date.today() + timedelta(days=30)),
        dict(title='Vocational Skills Development Fund', description='For students enrolled in vocational and technical institutions. Supporting skills acquisition to reduce unemployment and boost the local economy.', scholarship_type='vocational', amount=80000, slots=100, status='open', min_cgpa=None, application_start_date=date.today(), application_deadline=date.today() + timedelta(days=90)),
    ]
    for s in scholarships:
        Scholarship.objects.create(created_by=admin, **s)
    print(f'✓ {len(scholarships)} sample scholarships created')
else:
    print('✓ Scholarships already exist or no admin user found')
"

echo ""
echo "╔════════════════════════════════════════════════════════╗"
echo "║              Setup Complete!                           ║"
echo "╠════════════════════════════════════════════════════════╣"
echo "║  Run: python manage.py runserver                       ║"
echo "║  URL: http://127.0.0.1:8000                            ║"
echo "║                                                        ║"
echo "║  Admin Login:                                          ║"
echo "║    Email:    admin@plateau.gov.ng                      ║"
echo "║    Password: admin1234                                 ║"
echo "║                                                        ║"
echo "║  Admin Panel: http://127.0.0.1:8000/admin/             ║"
echo "╚════════════════════════════════════════════════════════╝"
echo ""
