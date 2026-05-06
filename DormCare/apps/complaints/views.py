from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from apps.accounts.decorators import student_required
from .models import Complaint
from services.complaint_service import create_complaint
from django.contrib import messages
from .forms import ComplaintForm

@login_required
@student_required
def student_complaint_list(request):
    profile = getattr(request.user, 'student_profile', None)
    
    if request.method == 'POST':
        form = ComplaintForm(request.POST)
        if form.is_valid():
            try:
                create_complaint(
                    student_profile=profile,
                    title=form.cleaned_data['title'],
                    category=form.cleaned_data['category'],
                    priority=form.cleaned_data['priority'],
                    description=form.cleaned_data['description']
                )
                messages.success(request, 'Complaint submitted successfully!')
                return redirect('student_complaint_list')
            except ValueError as e:
                messages.error(request, str(e))
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = ComplaintForm()
        
    complaints = Complaint.objects.filter(student=profile).order_by('-created_at')
    
    stats = {
        'total': complaints.count(),
        'pending': complaints.filter(status='Pending').count(),
        'resolved': complaints.filter(status='Resolved').count(),
        'in_progress': complaints.filter(status='In Progress').count(),
    }
        
    return render(request, 'complaints/student_list.html', {
        'form': form,
        'complaints': complaints,
        'stats': stats,
        'profile': profile
    })

@login_required
@student_required
def student_complaint_edit(request, pk):
    profile = getattr(request.user, 'student_profile', None)
    complaint = get_object_or_404(Complaint, pk=pk, student=profile)
    
    if complaint.status != 'Pending':
        messages.error(request, 'You can only edit pending complaints.')
        return redirect('student_complaint_list')
        
    if request.method == 'POST':
        form = ComplaintForm(request.POST, instance=complaint)
        if form.is_valid():
            form.save()
            messages.success(request, 'Complaint updated successfully!')
            return redirect('student_complaint_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = ComplaintForm(instance=complaint)
        
    # If accessed via GET, render a simple page or handle differently
    # Since we want modals, the GET request might not be used if we submit to this endpoint directly,
    # but we can return the list page with the edit form if we want to be robust.
    # For now, let's redirect back to list on GET as we expect modal POSTs.
    return redirect('student_complaint_list')

@login_required
@student_required
def student_complaint_delete(request, pk):
    profile = getattr(request.user, 'student_profile', None)
    complaint = get_object_or_404(Complaint, pk=pk, student=profile)
    
    if complaint.status != 'Pending':
        messages.error(request, 'You can only delete pending complaints.')
        return redirect('student_complaint_list')
        
    if request.method == 'POST':
        complaint.delete()
        messages.success(request, 'Complaint deleted successfully!')
        
    return redirect('student_complaint_list')
