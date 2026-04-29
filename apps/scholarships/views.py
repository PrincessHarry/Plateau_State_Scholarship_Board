"""
scholarships/views.py
"""
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from .models import Scholarship
from .forms import ScholarshipForm


def scholarship_list(request):
    scholarships = Scholarship.objects.filter(status='open').order_by('-created_at')
    paginator = Paginator(scholarships, 9)
    page = paginator.get_page(request.GET.get('page'))
    return render(request, 'scholarships/list.html', {'page_obj': page, 'scholarships': page.object_list})


def scholarship_detail(request, slug):
    scholarship = get_object_or_404(Scholarship, slug=slug)
    user_applied = False
    if request.user.is_authenticated:
        user_applied = scholarship.applications.filter(applicant=request.user).exists()
    return render(request, 'scholarships/detail.html', {
        'scholarship': scholarship,
        'user_applied': user_applied
    })


@login_required
def scholarship_create(request):
    if not request.user.is_admin_user:
        messages.error(request, "Access denied.")
        return redirect('dashboard:home')
    form = ScholarshipForm()
    if request.method == 'POST':
        form = ScholarshipForm(request.POST)
        if form.is_valid():
            s = form.save(commit=False)
            s.created_by = request.user
            s.save()
            messages.success(request, "Scholarship created successfully.")
            return redirect('scholarships:detail', slug=s.slug)
    return render(request, 'scholarships/form.html', {'form': form, 'title': 'Create Scholarship'})


@login_required
def scholarship_edit(request, slug):
    if not request.user.is_admin_user:
        messages.error(request, "Access denied.")
        return redirect('dashboard:home')
    scholarship = get_object_or_404(Scholarship, slug=slug)
    form = ScholarshipForm(instance=scholarship)
    if request.method == 'POST':
        form = ScholarshipForm(request.POST, instance=scholarship)
        if form.is_valid():
            form.save()
            messages.success(request, "Scholarship updated.")
            return redirect('scholarships:detail', slug=scholarship.slug)
    return render(request, 'scholarships/form.html', {'form': form, 'title': 'Edit Scholarship', 'scholarship': scholarship})
