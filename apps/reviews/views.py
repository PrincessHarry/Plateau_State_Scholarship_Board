"""reviews/views.py"""
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from apps.applications.models import Application
from .models import Review
from .forms import ReviewForm

@login_required
def review_application(request, pk):
    if not (request.user.is_reviewer or request.user.is_admin_user):
        messages.error(request, "Access denied.")
        return redirect('dashboard:home')
    application = get_object_or_404(Application, pk=pk)
    review, _ = Review.objects.get_or_create(application=application, defaults={'reviewer': request.user})
    form = ReviewForm(instance=review)
    if request.method == 'POST':
        form = ReviewForm(request.POST, instance=review)
        if form.is_valid():
            r = form.save(commit=False)
            r.reviewer = request.user
            r.save()
            messages.success(request, "Review saved.")
            return redirect('dashboard:admin_home')
    return render(request, 'reviews/review_form.html', {'form': form, 'application': application, 'review': review})
