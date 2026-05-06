from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST, require_http_methods
from apps.accounts.decorators import admin_required, warden_required
from apps.rooms.models import Room
from apps.hostels.models import Hostel


@login_required
def room_create(request):
    # Only Admin or Warden can create rooms
    is_admin = request.user.is_superuser
    is_warden = request.user.groups.filter(name='Warden').exists()
    
    if not (is_admin or is_warden):
        return JsonResponse({'success': False, 'error': 'Permission denied'}, status=403)

    hostel_id = request.POST.get('hostel', '').strip()
    room_number = request.POST.get('room_number', '').strip()
    floor = request.POST.get('floor', '').strip()
    capacity = request.POST.get('capacity', '2').strip()

    # Warden can only create rooms in their own hostel
    if is_warden and not is_admin:
        from apps.hostels.models import Hostel
        warden_hostel = Hostel.objects.filter(warden=request.user).first()
        if not warden_hostel:
             return JsonResponse({'success': False, 'error': 'Warden has no assigned hostel'}, status=400)
        hostel_id = str(warden_hostel.pk)

    errors = {}
    if not hostel_id:
        errors['hostel'] = ['Please select a hostel.']
    if not room_number:
        errors['room_number'] = ['Room number is required.']
    if not floor:
        errors['floor'] = ['Floor is required.']
    try:
        floor = int(floor)
    except ValueError:
        errors['floor'] = ['Floor must be a number.']
    try:
        capacity = int(capacity)
        if capacity < 1:
            errors['capacity'] = ['Capacity must be at least 1.']
    except ValueError:
        errors['capacity'] = ['Capacity must be a number.']

    if errors:
        return JsonResponse({'success': False, 'errors': errors}, status=400)

    try:
        hostel = Hostel.objects.get(pk=hostel_id)
    except Hostel.DoesNotExist:
        return JsonResponse({'success': False, 'errors': {'hostel': ['Hostel not found.']}}, status=400)

    # Check for duplicate room number in same hostel
    if Room.objects.filter(hostel=hostel, room_number=room_number).exists():
        return JsonResponse({'success': False, 'errors': {'room_number': [f'Room {room_number} already exists in {hostel.name}.']}}, status=400)

    room = Room.objects.create(
        hostel=hostel,
        room_number=room_number,
        floor=floor,
        capacity=capacity,
    )

    return JsonResponse({
        'success': True,
        'room': {
            'id': room.pk,
            'room_number': room.room_number,
            'floor': room.floor,
            'capacity': room.capacity,
            'hostel': hostel.name,
            'vacant': room.get_vacancy(),
        }
    })


@login_required
def room_detail(request, pk):
    try:
        room = Room.objects.select_related('hostel').get(pk=pk)
    except Room.DoesNotExist:
        return JsonResponse({'error': 'Not found'}, status=404)

    return JsonResponse({
        'id': room.pk,
        'room_number': room.room_number,
        'floor': room.floor,
        'capacity': room.capacity,
        'hostel_id': room.hostel_id,
        'hostel_name': room.hostel.name,
        'occupied': room.get_occupied_count(),
        'vacant': room.get_vacancy(),
    })


@login_required
def room_update(request, pk):
    try:
        room = Room.objects.select_related('hostel').get(pk=pk)
    except Room.DoesNotExist:
        return JsonResponse({'error': 'Not found'}, status=404)

    is_admin = request.user.is_superuser
    is_warden = request.user.groups.filter(name='Warden').exists()
    
    if is_warden and not is_admin:
        if room.hostel.warden != request.user:
            return JsonResponse({'success': False, 'error': 'Permission denied'}, status=403)
    elif not is_admin:
        return JsonResponse({'success': False, 'error': 'Permission denied'}, status=403)
    try:
        room = Room.objects.select_related('hostel').get(pk=pk)
    except Room.DoesNotExist:
        return JsonResponse({'error': 'Not found'}, status=404)

    room_number = request.POST.get('room_number', '').strip()
    floor = request.POST.get('floor', '').strip()
    capacity = request.POST.get('capacity', '').strip()
    hostel_id = request.POST.get('hostel', '').strip()

    errors = {}
    if not room_number:
        errors['room_number'] = ['Room number is required.']
    try:
        floor = int(floor)
    except (ValueError, TypeError):
        errors['floor'] = ['Floor must be a number.']
    try:
        capacity = int(capacity)
        if capacity < 1:
            errors['capacity'] = ['Capacity must be at least 1.']
        # Can't reduce below current occupancy
        occupied = room.get_occupied_count()
        if capacity < occupied:
            errors['capacity'] = [f'Cannot reduce capacity below current occupancy ({occupied}).']
    except (ValueError, TypeError):
        errors['capacity'] = ['Capacity must be a number.']

    if errors:
        return JsonResponse({'success': False, 'errors': errors}, status=400)

    if hostel_id:
        try:
            room.hostel = Hostel.objects.get(pk=hostel_id)
        except Hostel.DoesNotExist:
            pass

    # Check duplicate in (possibly new) hostel
    if Room.objects.filter(hostel=room.hostel, room_number=room_number).exclude(pk=pk).exists():
        return JsonResponse({'success': False, 'errors': {'room_number': [f'Room {room_number} already exists in {room.hostel.name}.']}}, status=400)

    room.room_number = room_number
    room.floor = floor
    room.capacity = capacity
    room.save()

    return JsonResponse({
        'success': True,
        'room': {
            'id': room.pk,
            'room_number': room.room_number,
            'floor': room.floor,
            'capacity': room.capacity,
            'hostel': room.hostel.name,
            'vacant': room.get_vacancy(),
        }
    })


@login_required
def room_delete(request, pk):
    try:
        room = Room.objects.select_related('hostel').get(pk=pk)
    except Room.DoesNotExist:
        return JsonResponse({'error': 'Not found'}, status=404)

    is_admin = request.user.is_superuser
    is_warden = request.user.groups.filter(name='Warden').exists()
    
    if is_warden and not is_admin:
        if room.hostel.warden != request.user:
            return JsonResponse({'success': False, 'error': 'Permission denied'}, status=403)
    elif not is_admin:
        return JsonResponse({'success': False, 'error': 'Permission denied'}, status=403)

    if room.get_occupied_count() > 0:
        return JsonResponse({
            'success': False,
            'error': f'Room {room.room_number} has {room.get_occupied_count()} student(s). Please reassign them before deleting.'
        }, status=400)

    room.delete()
    return JsonResponse({'success': True})
