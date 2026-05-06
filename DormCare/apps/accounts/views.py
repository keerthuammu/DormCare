from django.shortcuts import render, redirect
from django.contrib.auth import login, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from services.student_service import register_student
from .forms import StudentRegistrationForm
from .decorators import student_required
from apps.complaints.models import Complaint

def register_view(request):
    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            import re
            first_name = form.cleaned_data['first_name'].strip()
            last_name = form.cleaned_data['last_name'].strip()
            # Auto-generate a clean username from first + last name
            username_base = re.sub(r'[^a-zA-Z0-9]', '', (first_name + last_name)).lower()
            username = username_base or 'user'
            counter = 1
            while User.objects.filter(username=username).exists():
                username = f"{username_base}{counter}"
                counter += 1

            user = User.objects.create_user(
                username=username,
                email=form.cleaned_data['email'],
                password=form.cleaned_data['password'],
                first_name=first_name,
                last_name=last_name,
            )

            register_student(
                user=user,
                phone=form.cleaned_data['phone'],
                department=form.cleaned_data['department'],
                year=form.cleaned_data['year'],
            )

            messages.success(request, 'Registration successful! Please wait for admin approval before you can access all features.')
            # Specify backend explicitly to avoid ValueError with multiple auth backends
            login(request, user, backend='apps.accounts.backends.EmailBackend')
            return redirect('dashboard')
    else:
        form = StudentRegistrationForm()
        
    return render(request, 'registration/register.html', {'form': form})


@login_required
@student_required
def student_my_profile(request):
    profile = getattr(request.user, 'student_profile', None)
    
    if request.method == 'POST':
        if 'change_password' in request.POST:
            password = request.POST.get('password')
            password_confirm = request.POST.get('password_confirm')
            
            if password and password == password_confirm:
                request.user.set_password(password)
                request.user.save()
                update_session_auth_hash(request, request.user)
                messages.success(request, 'Password updated successfully!')
            else:
                messages.error(request, 'Passwords do not match or are empty.')
            return redirect('student_my_profile')
            
        # Simple processing for the modal
        phone = request.POST.get('phone')
        department = request.POST.get('department')
        year = request.POST.get('year')
        email = request.POST.get('email')
        
        if email:
            request.user.email = email
            request.user.save()
            
        if profile:
            if phone: profile.phone = phone
            if department: profile.department = department
            if year: profile.year = year
            profile.save()
            
        messages.success(request, 'Profile updated successfully!')
        return redirect('student_my_profile')
        
    complaints = Complaint.objects.filter(student=profile)
    stats = {
        'total': complaints.count(),
        'pending': complaints.filter(status='Pending').count(),
        'resolved': complaints.filter(status='Resolved').count(),
        'in_progress': complaints.filter(status='In Progress').count(),
    }
    
    return render(request, 'accounts/student_profile.html', {
        'profile': profile,
        'stats': stats,
    })
