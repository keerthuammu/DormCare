from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST, require_http_methods
from apps.accounts.decorators import admin_required
from apps.complaints.models import Complaint


@login_required
@admin_required
def complaint_detail(request, pk):
    try:
        c = Complaint.objects.select_related('student__user', 'hostel').get(pk=pk)
    except Complaint.DoesNotExist:
        return JsonResponse({'error': 'Not found'}, status=404)
    return JsonResponse({
        'id': c.pk,
        'title': c.title,
        'description': c.description,
        'category': c.category,
        'priority': c.priority,
        'status': c.status,
        'hostel_id': c.hostel_id,
        'hostel_name': c.hostel.name,
        'student_name': c.student.user.get_full_name() or c.student.user.username,
        'student_email': c.student.user.email,
        'created_at': c.created_at.strftime('%b %d, %Y %I:%M %p'),
        'updated_at': c.updated_at.strftime('%b %d, %Y %I:%M %p'),
    })


@login_required
@admin_required
@require_http_methods(["POST"])
def complaint_update_status(request, pk):
    try:
        c = Complaint.objects.get(pk=pk)
    except Complaint.DoesNotExist:
        return JsonResponse({'error': 'Not found'}, status=404)

    new_status = request.POST.get('status', '').strip()
    valid = [s[0] for s in Complaint.STATUS_CHOICES]
    if new_status not in valid:
        return JsonResponse({'success': False, 'error': f'Invalid status: {new_status}'}, status=400)

    c.status = new_status
    c.save()
    return JsonResponse({'success': True, 'status': c.status})


@login_required
@admin_required
@require_http_methods(["POST"])
def complaint_update_priority(request, pk):
    try:
        c = Complaint.objects.get(pk=pk)
    except Complaint.DoesNotExist:
        return JsonResponse({'error': 'Not found'}, status=404)

    new_priority = request.POST.get('priority', '').strip()
    valid = [p[0] for p in Complaint.PRIORITY_CHOICES]
    if new_priority not in valid:
        return JsonResponse({'success': False, 'error': 'Invalid priority'}, status=400)

    c.priority = new_priority
    c.save()
    return JsonResponse({'success': True, 'priority': c.priority})


@login_required
@admin_required
@require_POST
def complaint_delete(request, pk):
    try:
        c = Complaint.objects.get(pk=pk)
    except Complaint.DoesNotExist:
        return JsonResponse({'error': 'Not found'}, status=404)
    c.delete()
    return JsonResponse({'success': True})
