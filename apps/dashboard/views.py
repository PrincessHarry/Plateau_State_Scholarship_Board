"""
dashboard/views.py - Landing page and Dashboard views
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Count, Sum, Q
from django.http import HttpResponse
import csv

from apps.accounts.models import CustomUser, ApplicantProfile
from apps.scholarships.models import Scholarship
from apps.applications.models import Application, Document, ApplicationTimeline
from apps.awards.models import Award, Payment


def landing_page(request):
    open_scholarships = Scholarship.objects.filter(status='open').order_by('-created_at')[:3]
    stats = {
        'total_beneficiaries': Application.objects.filter(status__in=['approved', 'paid']).count(),
        'open_scholarships':   Scholarship.objects.filter(status='open').count(),
        'total_applications':  Application.objects.count(),
        'total_disbursed':     Award.objects.aggregate(total=Sum('amount'))['total'] or 0,
    }
    return render(request, 'landing.html', {'open_scholarships': open_scholarships, 'stats': stats})


@login_required
def home(request):
    if request.user.is_admin_user:
        return redirect('dashboard:admin_home')
    elif request.user.is_reviewer:
        return redirect('dashboard:reviewer_home')
    return redirect('dashboard:applicant_home')


@login_required
def applicant_home(request):
    user = request.user
    profile, _ = ApplicantProfile.objects.get_or_create(user=user)
    applications = Application.objects.filter(applicant=user).select_related('scholarship').order_by('-created_at')
    open_scholarships = Scholarship.objects.filter(status='open').order_by('-created_at')[:4]
    stats = {
        'total':        applications.count(),
        'submitted':    applications.filter(status='submitted').count(),
        'under_review': applications.filter(status='under_review').count(),
        'approved':     applications.filter(status='approved').count(),
        'rejected':     applications.filter(status='rejected').count(),
        'paid':         applications.filter(status='paid').count(),
    }
    return render(request, 'dashboard/applicant.html', {
        'profile': profile,
        'applications': applications[:5],
        'open_scholarships': open_scholarships,
        'stats': stats,
    })


@login_required
def admin_home(request):
    if not request.user.is_admin_user:
        messages.error(request, "Access denied.")
        return redirect('dashboard:applicant_home')

    applications = Application.objects.select_related('applicant', 'scholarship').order_by('-created_at')

    status_filter     = request.GET.get('status', '')
    scholarship_filter = request.GET.get('scholarship', '')
    search            = request.GET.get('q', '')

    if status_filter:
        applications = applications.filter(status=status_filter)
    if scholarship_filter:
        applications = applications.filter(scholarship__id=scholarship_filter)
    if search:
        applications = applications.filter(
            Q(applicant__first_name__icontains=search) |
            Q(applicant__last_name__icontains=search) |
            Q(applicant__email__icontains=search)
        )

    scholarships = Scholarship.objects.all()
    stats = {
        'total_applications': Application.objects.count(),
        'pending':            Application.objects.filter(status='submitted').count(),
        'under_review':       Application.objects.filter(status='under_review').count(),
        'approved':           Application.objects.filter(status='approved').count(),
        'rejected':           Application.objects.filter(status='rejected').count(),
        'paid':               Application.objects.filter(status='paid').count(),
        'total_scholarships': Scholarship.objects.count(),
        'open_scholarships':  Scholarship.objects.filter(status='open').count(),
        'total_disbursed':    Payment.objects.filter(status='paid').aggregate(total=Sum('award__amount'))['total'] or 0,
        'total_applicants':   CustomUser.objects.filter(role='applicant').count(),
    }
    return render(request, 'dashboard/admin.html', {
        'applications':      applications[:30],
        'scholarships':      scholarships,
        'stats':             stats,
        'status_filter':     status_filter,
        'scholarship_filter': scholarship_filter,
        'search':            search,
        'status_choices':    Application.Status.choices,
    })


@login_required
def application_review_page(request, pk):
    """Admin AND reviewer can review applications."""
    if not (request.user.is_admin_user or request.user.is_reviewer):
        messages.error(request, "Access denied.")
        return redirect('dashboard:home')

    application = get_object_or_404(
        Application.objects.select_related('applicant', 'scholarship', 'applicant__applicant_profile'),
        pk=pk
    )
    documents = application.documents.all()
    timeline  = ApplicationTimeline.objects.filter(application=application).order_by('created_at')

    if request.method == 'POST':
        action  = request.POST.get('action')
        comment = request.POST.get('comment', '')

        if action == 'approve':
            application.status       = Application.Status.APPROVED
            application.admin_comment = comment
            application.reviewed_by  = request.user
            application.reviewed_at  = timezone.now()
            application.save()
            ApplicationTimeline.objects.create(application=application, status='approved', note=comment, created_by=request.user)
            # Auto-create award on approval
            from apps.awards.models import Award, Payment
            award, created = Award.objects.get_or_create(
                application=application,
                defaults={'amount': application.scholarship.amount, 'created_by': request.user}
            )
            if created:
                Payment.objects.create(award=award, processed_by=request.user)
            messages.success(request, f"Application approved for {application.applicant.full_name}. Award created.")

        elif action == 'reject':
            application.status       = Application.Status.REJECTED
            application.admin_comment = comment
            application.reviewed_by  = request.user
            application.reviewed_at  = timezone.now()
            application.save()
            ApplicationTimeline.objects.create(application=application, status='rejected', note=comment, created_by=request.user)
            messages.warning(request, f"Application rejected.")

        elif action == 'review':
            application.status = Application.Status.UNDER_REVIEW
            application.save()
            ApplicationTimeline.objects.create(application=application, status='under_review', note='Moved to review.', created_by=request.user)
            messages.info(request, "Application marked as under review.")

        return redirect('dashboard:review_application', pk=pk)

    return render(request, 'dashboard/review_application.html', {
        'application': application,
        'documents':   documents,
        'timeline':    timeline,
    })


@login_required
def reviewer_home(request):
    """Reviewer sees submitted + under_review applications."""
    if not (request.user.is_reviewer or request.user.is_admin_user):
        return redirect('dashboard:applicant_home')
    applications = Application.objects.filter(
        status__in=['submitted', 'under_review']
    ).select_related('applicant', 'scholarship', 'applicant__applicant_profile').order_by('-created_at')
    return render(request, 'dashboard/reviewer.html', {'applications': applications})


@login_required
def export_applications_csv(request):
    if not request.user.is_admin_user:
        messages.error(request, "Access denied.")
        return redirect('dashboard:home')
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="applications_export.csv"'
    writer = csv.writer(response)
    writer.writerow(['ID', 'Applicant Name', 'Email', 'Scholarship', 'Status', 'Institution', 'CGPA', 'State', 'Date Submitted'])
    for app in Application.objects.select_related('applicant', 'scholarship', 'applicant__applicant_profile'):
        p = getattr(app.applicant, 'applicant_profile', None)
        writer.writerow([app.id, app.applicant.full_name, app.applicant.email, app.scholarship.title,
                         app.get_status_display(), p.institution if p else '', p.cgpa if p else '',
                         p.get_state_of_origin_display() if p else '', app.created_at.strftime('%Y-%m-%d')])
    return response


@login_required
def disburse_payment(request, award_id):
    """Automated disbursement: mark payment as paid and notify applicant."""
    if not request.user.is_admin_user:
        messages.error(request, "Access denied.")
        return redirect('dashboard:home')

    from apps.awards.models import Award, Payment
    award = get_object_or_404(Award, pk=award_id)

    if request.method == 'POST':
        payment, _ = Payment.objects.get_or_create(award=award, defaults={'processed_by': request.user})
        payment.status       = Payment.Status.PAID
        payment.payment_date = timezone.now().date()
        payment.reference    = f"PSSB-{award.id:06d}-{timezone.now().strftime('%Y%m%d')}"
        payment.processed_by = request.user
        payment.notes        = request.POST.get('notes', '')
        payment.save()

        award.application.status = 'paid'
        award.application.save()

        ApplicationTimeline.objects.create(
            application=award.application,
            status='paid',
            note=f"Payment of ₦{award.amount:,} disbursed. Ref: {payment.reference}",
            created_by=request.user
        )

        # Send email notification
        try:
            from django.core.mail import send_mail
            from django.conf import settings
            applicant = award.application.applicant
            send_mail(
                subject='Plateau State Scholarship Board — Payment Disbursed',
                message=f"""Dear {applicant.full_name},

We are pleased to inform you that your scholarship award of ₦{award.amount:,} from the Plateau State Scholarship Board has been successfully disbursed.

Payment Reference: {payment.reference}
Date: {payment.payment_date.strftime('%B %d, %Y')}
Amount: ₦{award.amount:,}

The funds will reflect in your registered account within 1-3 business days.

Congratulations and best wishes in your academic journey.

Plateau State Scholarship Board
Jos, Plateau State, Nigeria""",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[applicant.email],
                fail_silently=True,
            )
        except Exception:
            pass  # Email failure should not block disbursement

        messages.success(request, f"Payment of ₦{award.amount:,} disbursed to {award.application.applicant.full_name}. Ref: {payment.reference}")
    return redirect('awards:list')
