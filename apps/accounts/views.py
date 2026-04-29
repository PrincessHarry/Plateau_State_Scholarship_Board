"""
accounts/views.py - Authentication and Profile Views
"""
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from .forms import (
    RegistrationForm, LoginForm, ApplicantProfileForm,
    AcademicProfileForm, BankingProfileForm, UserUpdateForm, ReviewerProfileForm
)
from .models import ApplicantProfile


def register(request):
    if request.user.is_authenticated:
        return redirect('dashboard:home')
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome, {user.first_name}! Please complete your profile.")
            return redirect('accounts:profile')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = RegistrationForm()
    return render(request, 'accounts/register.html', {'form': form})


def user_login(request):
    if request.user.is_authenticated:
        return redirect('dashboard:home')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.first_name}!")
            return redirect(request.GET.get('next', 'dashboard:home'))
        else:
            messages.error(request, "Invalid email or password.")
    else:
        form = LoginForm()
    return render(request, 'accounts/login.html', {'form': form})


@require_http_methods(["POST"])
def user_logout(request):
    logout(request)
    messages.info(request, "You have been signed out.")
    return redirect('landing')


@login_required
def profile(request):
    user = request.user
    profile_obj, _ = ApplicantProfile.objects.get_or_create(user=user)

    # Reviewers only see personal info
    is_reviewer = user.is_reviewer and not user.is_admin_user

    personal_form = (ReviewerProfileForm if is_reviewer else ApplicantProfileForm)(instance=profile_obj)
    academic_form = AcademicProfileForm(instance=profile_obj)
    banking_form  = BankingProfileForm(instance=profile_obj)
    user_form     = UserUpdateForm(instance=user)

    if request.method == 'POST':
        section = request.POST.get('section')

        if section == 'personal':
            FormClass = ReviewerProfileForm if is_reviewer else ApplicantProfileForm
            personal_form = FormClass(request.POST, request.FILES, instance=profile_obj)
            user_form = UserUpdateForm(request.POST, instance=user)
            if personal_form.is_valid() and user_form.is_valid():
                personal_form.save()
                user_form.save()
                messages.success(request, "Personal information updated.")
                return redirect('accounts:profile')

        elif section == 'academic' and not is_reviewer:
            academic_form = AcademicProfileForm(request.POST, instance=profile_obj)
            if academic_form.is_valid():
                academic_form.save()
                messages.success(request, "Academic information updated.")
                return redirect('accounts:profile')

        elif section == 'banking' and not is_reviewer:
            banking_form = BankingProfileForm(request.POST, instance=profile_obj)
            if banking_form.is_valid():
                banking_form.save()
                messages.success(request, "Banking details updated.")
                return redirect('accounts:profile')

    return render(request, 'accounts/profile.html', {
        'profile': profile_obj,
        'personal_form': personal_form,
        'academic_form': academic_form,
        'banking_form': banking_form,
        'user_form': user_form,
        'is_reviewer': is_reviewer,
    })
