from django.http import JsonResponse
from django.contrib.auth.models import User, Group
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST, require_http_methods
from apps.accounts.decorators import admin_required
from apps.accounts.models import StudentProfile
from apps.hostels.models import Hostel
from apps.rooms.models import Room


@login_required
@admin_required
def student_detail(request, pk):
    try:
        profile = StudentProfile.objects.select_related('user', 'hostel', 'room').get(pk=pk)
    except StudentProfile.DoesNotExist:
        return JsonResponse({'error': 'Not found'}, status=404)

    return JsonResponse({
        'id': profile.pk,
        'first_name': profile.user.first_name,
        'last_name': profile.user.last_name,
        'username': profile.user.username,
        'email': profile.user.email,
        'phone': profile.phone,
        'department': profile.department,
        'year': profile.year,
        'approved': profile.approved,
        'hostel_id': profile.hostel_id,
        'room_id': profile.room_id,
    })


@login_required
@admin_required
@require_http_methods(["POST"])
def student_update(request, pk):
    try:
        profile = StudentProfile.objects.select_related('user').get(pk=pk)
    except StudentProfile.DoesNotExist:
        return JsonResponse({'error': 'Not found'}, status=404)

    user = profile.user
    user.first_name = request.POST.get('first_name', '').strip()
    user.last_name = request.POST.get('last_name', '').strip()
    email = request.POST.get('email', '').strip()
    if email and User.objects.filter(email=email).exclude(pk=user.pk).exists():
        return JsonResponse({'success': False, 'errors': {'email': ['Email already in use.']}}, status=400)
    user.email = email
    user.save()

    profile.phone = request.POST.get('phone', '').strip()
    profile.department = request.POST.get('department', '').strip()
    profile.year = int(request.POST.get('year', 1) or 1)

    hostel_id = request.POST.get('hostel', '').strip()
    room_id = request.POST.get('room', '').strip()

    profile.hostel = Hostel.objects.get(pk=hostel_id) if hostel_id else None
    profile.room = Room.objects.get(pk=room_id) if room_id else None
    profile.save()

    return JsonResponse({
        'success': True,
        'student': {
            'id': profile.pk,
            'name': user.get_full_name() or user.username,
            'department': profile.department,
            'year': profile.year,
        }
    })


@login_required
@admin_required
@require_POST
def student_approve(request, pk):
    try:
        profile = StudentProfile.objects.select_related('user').get(pk=pk)
    except StudentProfile.DoesNotExist:
        return JsonResponse({'error': 'Not found'}, status=404)

    profile.approved = True
    profile.save()

    # Ensure user is in Student group
    student_group, _ = Group.objects.get_or_create(name='Student')
    profile.user.groups.add(student_group)

    return JsonResponse({
        'success': True,
        'name': profile.user.get_full_name() or profile.user.username
    })


@login_required
@admin_required
@require_POST
def student_reject(request, pk):
    try:
        profile = StudentProfile.objects.select_related('user').get(pk=pk)
    except StudentProfile.DoesNotExist:
        return JsonResponse({'error': 'Not found'}, status=404)

    profile.approved = False
    profile.save()

    return JsonResponse({'success': True})


@login_required
@admin_required
@require_POST
def student_delete(request, pk):
    try:
        profile = StudentProfile.objects.select_related('user').get(pk=pk)
    except StudentProfile.DoesNotExist:
        return JsonResponse({'error': 'Not found'}, status=404)

    user = profile.user
    profile.delete()
    user.delete()
    return JsonResponse({'success': True})


@login_required
@admin_required
def rooms_by_hostel(request, hostel_id):
    """Return available rooms for a given hostel (for AJAX room dropdown)."""
    rooms = Room.objects.filter(hostel_id=hostel_id)
    data = [
        {
            'id': r.pk,
            'label': f"Room {r.room_number} (Floor {r.floor}) — {r.get_vacancy()} / {r.capacity} vacant",
            'vacant': r.get_vacancy(),
        }
        for r in rooms
    ]
    return JsonResponse({'rooms': data})
