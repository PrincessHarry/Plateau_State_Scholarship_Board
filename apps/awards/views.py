"""awards/views.py"""
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum
from .models import Award, Payment


@login_required
def award_list(request):
    if not request.user.is_admin_user:
        messages.error(request, "Access denied.")
        return redirect('dashboard:home')
    awards = Award.objects.select_related(
        'application__applicant',
        'application__applicant__applicant_profile',
        'application__scholarship',
        'payment'
    ).all().order_by('-created_at')
    paid_count  = awards.filter(payment__status='paid').count()
    total_value = awards.aggregate(t=Sum('amount'))['t'] or 0
    pending_value = awards.exclude(payment__status='paid').aggregate(t=Sum('amount'))['t'] or 0
    return render(request, 'awards/list.html', {
        'awards': awards,
        'paid_count': paid_count,
        'total_value': total_value,
        'pending_value': pending_value,
    })


@login_required
def create_award(request, application_id):
    if not request.user.is_admin_user:
        messages.error(request, "Access denied.")
        return redirect('dashboard:home')
    from apps.applications.models import Application
    application = get_object_or_404(Application, pk=application_id, status='approved')
    if hasattr(application, 'award'):
        messages.warning(request, "Award already exists.")
        return redirect('awards:list')
    award = Award.objects.create(application=application, amount=application.scholarship.amount, created_by=request.user)
    Payment.objects.create(award=award, processed_by=request.user)
    messages.success(request, f"Award created for {application.applicant.full_name}.")
    return redirect('awards:list')


@login_required
def mark_paid(request, award_id):
    """Legacy endpoint - redirects to new disburse flow."""
    return redirect('dashboard:disburse_payment', award_id=award_id)
