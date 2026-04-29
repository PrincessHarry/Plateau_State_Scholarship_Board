"""
Management command: python manage.py seed_demo
Seeds the database with demo users, scholarships, and applications.
"""
from django.core.management.base import BaseCommand
from datetime import date, timedelta
import random


class Command(BaseCommand):
    help = 'Seeds demo data for testing'

    def handle(self, *args, **options):
        from apps.accounts.models import CustomUser, ApplicantProfile
        from apps.scholarships.models import Scholarship
        from apps.applications.models import Application, ApplicationTimeline

        self.stdout.write(self.style.MIGRATE_HEADING('\nSeeding demo data...\n'))

        # Admin
        admin, created = CustomUser.objects.get_or_create(
            email='admin@plateau.gov.ng',
            defaults=dict(username='admin@plateau.gov.ng', first_name='Board', last_name='Admin',
                          role='admin', is_staff=True, is_superuser=True, phone_number='08000000001')
        )
        if created:
            admin.set_password('admin1234')
            admin.save()
        self.stdout.write(self.style.SUCCESS('  admin@plateau.gov.ng / admin1234'))

        # Reviewer
        reviewer, created = CustomUser.objects.get_or_create(
            email='reviewer@plateau.gov.ng',
            defaults=dict(username='reviewer@plateau.gov.ng', first_name='Samuel', last_name='Dung',
                          role='reviewer', phone_number='08000000002')
        )
        if created:
            reviewer.set_password('review1234')
            reviewer.save()
            ApplicantProfile.objects.get_or_create(user=reviewer)
        self.stdout.write(self.style.SUCCESS('  reviewer@plateau.gov.ng / review1234'))

        # Applicants
        applicants_data = [
            ('amina.ibrahim@email.com', 'Amina', 'Ibrahim', '08012345001', 3.85, 'University of Jos', 'Computer Science', '300L', 'plateau'),
            ('chukwudi.obi@email.com', 'Chukwudi', 'Obi', '08012345002', 4.12, 'University of Jos', 'Business Admin', '200L', 'plateau'),
            ('fatima.musa@email.com', 'Fatima', 'Musa', '08012345003', 3.45, 'Plateau State Polytechnic', 'Electrical Engineering', '400L', 'plateau'),
            ('david.gyang@email.com', 'David', 'Gyang', '08012345004', 3.92, 'University of Jos', 'Medicine & Surgery', '500L', 'plateau'),
            ('blessing.pwol@email.com', 'Blessing', 'Pwol', '08012345005', 3.20, 'ATBU Bauchi', 'Architecture', '300L', 'plateau'),
        ]
        applicants = []
        for email, fn, ln, phone, cgpa, inst, dept, level, state in applicants_data:
            user, created = CustomUser.objects.get_or_create(
                email=email,
                defaults=dict(username=email, first_name=fn, last_name=ln,
                              role='applicant', phone_number=phone)
            )
            if created:
                user.set_password('applicant1234')
                user.save()
            profile, _ = ApplicantProfile.objects.get_or_create(user=user, defaults=dict(
                institution=inst, department=dept, course_of_study=dept,
                current_level=level, cgpa=cgpa, state_of_origin=state,
                matric_number=f'JOS/{random.randint(2018,2021)}/{random.randint(1000,9999)}',
                bank_name='First Bank Nigeria',
                account_number=f'30{random.randint(10000000,99999999)}',
                account_name=f'{fn} {ln}',
            ))
            applicants.append(user)
        self.stdout.write(self.style.SUCCESS(f'  {len(applicants)} applicants ready (password: applicant1234)'))

        # Scholarships
        if Scholarship.objects.count() == 0:
            scholarships_data = [
                # The main Plateau tertiary blanket scholarship
                ('Plateau State Tertiary Institution Scholarship', 
                 'A blanket scholarship covering all undergraduate students enrolled in Plateau State tertiary institutions including University of Jos, Plateau State University (PLASU), Plateau State Polytechnic, College of Education Gindiri, and other accredited institutions. Every qualifying Plateau State indigene in a Plateau State institution receives ₦20,000 per session.', 
                 'undergraduate', 20000, 5000, None, 90),
                ('Plateau State Excellence Scholarship',
                 'For outstanding undergraduate students from Plateau State with excellent academic records attending any accredited Nigerian university. Open to all Plateau State students meeting the eligibility criteria.', 
                 'undergraduate', 15000, 0, 3.5, 60),
                ('STEM Future Leaders Award',
                 'For students studying Science, Technology, Engineering, and Mathematics disciplines. Building the next generation of technical innovators from Plateau State.',
                 'undergraduate', 200000, 25, 3.0, 45),
                ('Postgraduate Research Grant',
                 'Supporting Plateau indigenes pursuing postgraduate studies and research at any Nigerian university. Priority given to research relevant to Plateau State development.',
                 'postgraduate', 350000, 10, 4.0, 30),
                ('Vocational Skills Development Fund',
                 'For students enrolled in vocational and technical institutions. Supporting skills acquisition to reduce unemployment and boost the local economy.',
                 'vocational', 80000, 100, None, 90),
                ("Governor's Merit Award",
                 'A prestigious merit-based award for the top graduating students from Plateau State with exceptional academic achievement and community service.',
                 'undergraduate', 500000, 5, 4.5, 20),
            ]
            for title, desc, stype, amount, slots, min_cgpa, days in scholarships_data:
                Scholarship.objects.create(
                    title=title, description=desc, scholarship_type=stype,
                    amount=amount, slots=slots, status='open',
                    min_cgpa=min_cgpa,
                    application_start_date=date.today(),
                    application_deadline=date.today() + timedelta(days=days),
                    created_by=admin
                )
            self.stdout.write(self.style.SUCCESS(f'  {len(scholarships_data)} scholarships created'))

        # Sample applications with different statuses
        scholarships = list(Scholarship.objects.all())
        statuses = ['submitted', 'under_review', 'approved', 'paid', 'rejected']
        for i, applicant in enumerate(applicants):
            scholarship = scholarships[i % len(scholarships)]
            app, created = Application.objects.get_or_create(
                applicant=applicant, scholarship=scholarship,
                defaults=dict(
                    status=statuses[i],
                    personal_statement=f'I am a dedicated student from Plateau State. This scholarship will help me complete my {applicant.applicant_profile.course_of_study} degree.',
                    why_deserve='I have demonstrated academic excellence and strong community involvement.',
                )
            )
            if created:
                ApplicationTimeline.objects.create(application=app, status='submitted', created_by=applicant)
                if app.status in ('under_review', 'approved', 'paid', 'rejected'):
                    ApplicationTimeline.objects.create(application=app, status='under_review', created_by=admin)
                if app.status in ('approved', 'paid'):
                    ApplicationTimeline.objects.create(application=app, status='approved', note='Meets all criteria.', created_by=admin)
                    from apps.awards.models import Award, Payment
                    award, _ = Award.objects.get_or_create(application=app, defaults={'amount': scholarship.amount, 'created_by': admin})
                    if app.status == 'paid':
                        Payment.objects.get_or_create(award=award, defaults={
                            'status': 'paid', 'payment_date': date.today(),
                            'reference': f'PSSB-{award.id:06d}-{date.today().strftime("%Y%m%d")}',
                            'processed_by': admin
                        })
                        ApplicationTimeline.objects.create(application=app, status='paid', note=f'Payment disbursed.', created_by=admin)
                if app.status == 'rejected':
                    ApplicationTimeline.objects.create(application=app, status='rejected', note='Does not meet minimum CGPA requirement.', created_by=admin)

        self.stdout.write(self.style.SUCCESS('  Sample applications + awards created'))
        self.stdout.write(self.style.MIGRATE_HEADING('\nDemo seed complete!\n'))
