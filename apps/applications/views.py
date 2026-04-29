"""
applications/views.py - Application submission and management
"""
import csv
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from django.utils import timezone
from django.db.models import Q
from .models import *
from .forms import ApplicationStep1Form, ApplicationStep2Form, DocumentUploadForm
from apps.scholarships.models import Scholarship

# Required document types for undergraduate applications
REQUIRED_DOC_TYPES = [
    ('admission_letter', 'Admission Letter'),
    ('transcript', 'Academic Transcript / Result'),
    ('state_of_origin', 'State of Origin / Indigene Certificate'),
]


@login_required
def apply(request, slug):
    """Multi-step scholarship application with mandatory document upload."""
    scholarship = get_object_or_404(Scholarship, slug=slug, status='open')

    step = int(request.GET.get('step', 1))
    app_id = request.GET.get('app_id')
    existing_app = Application.objects.filter(applicant=request.user, scholarship=scholarship).first()
    if existing_app and step != 3:
        messages.warning(request, "You have already applied for this scholarship.")
        return redirect('applications:my_applications')
    if step == 3 and not app_id and existing_app:
        app_id = existing_app.id

    if request.method == 'POST':
        step = int(request.POST.get('step', 1))
        app_id = request.POST.get('app_id') or request.GET.get('app_id')
        existing_app = Application.objects.filter(applicant=request.user, scholarship=scholarship).first()
        if step == 3 and not app_id and existing_app:
            app_id = existing_app.id

        if step == 1:
            form = ApplicationStep1Form(request.POST)
            if form.is_valid():
                request.session['app_step1'] = form.cleaned_data
                return redirect(f'/applications/apply/{slug}/?step=2')
            else:
                context = {
                    'scholarship': scholarship,
                    'step': step,
                    'required_docs': REQUIRED_DOC_TYPES,
                    'form': form,
                }
                return render(request, 'applications/apply.html', context)

        elif step == 2:
            form = ApplicationStep2Form(request.POST)
            if form.is_valid():
                request.session['app_step2'] = form.cleaned_data
                return redirect(f'/applications/apply/{slug}/?step=3')
            else:
                context = {
                    'scholarship': scholarship,
                    'step': step,
                    'required_docs': REQUIRED_DOC_TYPES,
                    'form': form,
                }
                return render(request, 'applications/apply.html', context)

        elif step == 3:
            app_id = request.POST.get('app_id') or request.GET.get('app_id') or app_id
            existing_app = existing_app if 'existing_app' in locals() else Application.objects.filter(applicant=request.user, scholarship=scholarship).first()
            app = get_object_or_404(Application, id=app_id, applicant=request.user) if app_id else existing_app

            finish = request.POST.get('finish')
            uploaded_file = request.FILES.get('file')

            if finish:
                if uploaded_file:
                    doc_form = DocumentUploadForm(request.POST, request.FILES)
                    if doc_form.is_valid():
                        if not app:
                            step1_data = request.session.get('app_step1', {})
                            step2_data = request.session.get('app_step2', {})
                            if not step1_data or not step2_data:
                                messages.error(request, "Please complete the previous steps before uploading documents.")
                                return redirect(f'/applications/apply/{slug}/?step=1')
                            app = Application.objects.create(
                                applicant=request.user,
                                scholarship=scholarship,
                                personal_statement=step1_data.get('personal_statement', ''),
                                why_deserve=step1_data.get('why_deserve', ''),
                                career_goals=step2_data.get('career_goals', ''),
                                status=Application.Status.SUBMITTED,
                            )
                            app.check_eligibility()

                        doc = Document(
                            application=app,
                            document_type=doc_form.cleaned_data['document_type'],
                            file=uploaded_file,
                            original_filename=uploaded_file.name,
                            file_size=uploaded_file.size,
                        )
                        doc.save()
                        messages.success(request, f"Document '{doc.get_document_type_display()}' uploaded and application submitted.")
                        return redirect(f'/applications/apply/{slug}/?step=4&app_id={app.id}')
                    else:
                        for field, errors in doc_form.errors.items():
                            for error in errors:
                                messages.error(request, f"{error}")
                        return redirect(f'/applications/apply/{slug}/?step=3' + (f'&app_id={app.id}' if app else ''))
                if not app or app.documents.count() == 0:
                    messages.error(request, "You must upload at least one document (e.g. Admission Letter) before submitting.")
                    return redirect(f'/applications/apply/{slug}/?step=3' + (f'&app_id={app.id}' if app else ''))
                messages.success(request, "Application submitted successfully with documents!")
                return redirect(f'/applications/apply/{slug}/?step=4&app_id={app.id}')

            # Handle document upload
            doc_form = DocumentUploadForm(request.POST, request.FILES)
            if doc_form.is_valid():
                if not app:
                    step1_data = request.session.get('app_step1', {})
                    step2_data = request.session.get('app_step2', {})
                    if not step1_data or not step2_data:
                        messages.error(request, "Please complete the previous steps before uploading documents.")
                        return redirect(f'/applications/apply/{slug}/?step=1')
                    app = Application.objects.create(
                        applicant=request.user,
                        scholarship=scholarship,
                        personal_statement=step1_data.get('personal_statement', ''),
                        why_deserve=step1_data.get('why_deserve', ''),
                        career_goals=step2_data.get('career_goals', ''),
                        status=Application.Status.SUBMITTED,
                    )
                    app.check_eligibility()

                uploaded_file = doc_form.cleaned_data['file']
                doc = Document(
                    application=app,
                    document_type=doc_form.cleaned_data['document_type'],
                    file=uploaded_file,
                    original_filename=uploaded_file.name,
                    file_size=uploaded_file.size,
                )
                doc.save()

                messages.success(request, f"Document '{doc.get_document_type_display()}' uploaded successfully.")
                return redirect(f'/applications/apply/{slug}/?step=3&app_id={app.id}')
            else:
                for field, errors in doc_form.errors.items():
                    for error in errors:
                        messages.error(request, f"{error}")
                return redirect(f'/applications/apply/{slug}/?step=3' + (f'&app_id={app.id}' if app else ''))

    # GET context
    context = {
        'scholarship': scholarship,
        'step': step,
        'required_docs': REQUIRED_DOC_TYPES,
    }

    if step == 1:
        context['form'] = ApplicationStep1Form(initial=request.session.get('app_step1', {}))
    elif step == 2:
        context['form'] = ApplicationStep2Form(initial=request.session.get('app_step2', {}))
    elif step == 3:
        app_id = request.GET.get('app_id')
        context['form'] = DocumentUploadForm()
        context['doc_types'] = Document.DocumentType.choices
        if app_id:
            app = get_object_or_404(Application, id=app_id, applicant=request.user)
            context['application'] = app
            context['uploaded_docs'] = app.documents.all()
        else:
            context['application'] = None
            context['uploaded_docs'] = []
    elif step == 4:
        app_id = request.GET.get('app_id')
        app = get_object_or_404(Application, id=app_id, applicant=request.user)
        context['application'] = app
        context['uploaded_docs'] = app.documents.all()

    return render(request, 'applications/apply.html', context)


@login_required
def my_applications(request):
    apps = Application.objects.filter(applicant=request.user).select_related('scholarship').order_by('-created_at')
    return render(request, 'applications/my_applications.html', {'applications': apps})


@login_required
def application_detail(request, pk):
    app = get_object_or_404(Application, pk=pk, applicant=request.user)
    timeline = getattr(app, 'timeline', None)
    return render(request, 'applications/detail.html', {
        'application': app,
        'timeline': timeline.all().order_by('created_at') if timeline else [],
    })


def admin_required(view_func):
    from functools import wraps
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_admin_user:
            messages.error(request, "Access denied.")
            return redirect('dashboard:home')
        return view_func(request, *args, **kwargs)
    from django.contrib.auth.decorators import login_required as lr
    return lr(wrapper)


@admin_required
def admin_applications(request):
    applications = Application.objects.select_related('applicant', 'scholarship').order_by('-created_at')

    status_filter = request.GET.get('status', '')
    scholarship_filter = request.GET.get('scholarship', '')
    search = request.GET.get('q', '')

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

    from apps.scholarships.models import Scholarship
    scholarships = Scholarship.objects.all()

    return render(request, 'dashboard/admin.html', {
        'applications': applications[:30],
        'scholarships': scholarships,
        'status_filter': status_filter,
        'scholarship_filter': scholarship_filter,
        'search': search,
        'status_choices': Application.Status.choices,
    })


@login_required
def review_application(request, pk):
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

        return redirect('applications:review', pk=pk)

    return render(request, 'dashboard/review_application.html', {
        'application': application,
        'documents':   documents,
        'timeline':    timeline,
    })


@admin_required
def export_applications_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="applications.csv"'
    writer = csv.writer(response)
    writer.writerow(['ID', 'Applicant', 'Email', 'Scholarship', 'Status', 'Submitted', 'Institution', 'CGPA', 'State'])
    for app in Application.objects.select_related('applicant', 'scholarship').all():
        p = getattr(app.applicant, 'applicant_profile', None)
        writer.writerow([app.id, app.applicant.full_name, app.applicant.email, app.scholarship.title,
                         app.get_status_display(), app.created_at.strftime('%Y-%m-%d'),
                         p.institution if p else '', p.cgpa if p else '', p.state_of_origin if p else ''])
    return response
