from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from apps.accounts.decorators import admin_required, warden_required, student_required
from apps.hostels.models import Hostel
from apps.rooms.models import Room
from apps.complaints.models import Complaint
from apps.accounts.models import StudentProfile
from django.contrib.auth.models import User, Group
from apps.accounts.forms import WardenAddStudentForm, WardenEditStudentForm
from django.views.decorators.http import require_POST
from django.http import JsonResponse
from services.room_service import allocate_room, deallocate_room, RoomAllocationError


@login_required
def dashboard_redirect(request):
    if request.user.is_superuser:
        return redirect('admin_dashboard')
    elif request.user.groups.filter(name='Warden').exists():
        return redirect('warden_dashboard')
    elif request.user.groups.filter(name='Student').exists():
        return redirect('student_dashboard')
    else:
        return redirect('landing')


# ─── Admin Views ────────────────────────────────────────────────────────────

def _build_analytics_context():
    """Compute all analytics data from models. Shared by dashboard and PDF export."""
    from django.db.models import Count, Sum, Q
    from django.contrib.auth.models import Group

    # Basic counts
    student_count = StudentProfile.objects.count()
    hostel_count = Hostel.objects.count()
    warden_group = Group.objects.filter(name='Warden').first()
    warden_count = warden_group.user_set.count() if warden_group else 0

    # Room stats
    all_rooms = Room.objects.select_related('hostel').all()
    total_rooms = all_rooms.count()
    total_capacity = sum(r.capacity for r in all_rooms)
    total_occupied = sum(r.get_occupied_count() for r in all_rooms)
    total_vacant = total_capacity - total_occupied
    occupancy_rate = round((total_occupied / total_capacity * 100) if total_capacity > 0 else 0)
    occupied_rooms = sum(1 for r in all_rooms if r.get_occupied_count() > 0)

    # Complaint stats
    total_complaints = Complaint.objects.count()
    resolved_count = Complaint.objects.filter(status='Resolved').count()
    resolution_rate = round((resolved_count / total_complaints * 100) if total_complaints > 0 else 0)

    complaints_by_status = list(
        Complaint.objects.values('status').annotate(count=Count('id')).order_by('-count')
    )
    complaints_by_category = list(
        Complaint.objects.values('category').annotate(count=Count('id')).order_by('-count')
    )
    recent_complaints = Complaint.objects.select_related('student__user', 'hostel').order_by('-created_at')[:20]

    # Per-hostel occupancy stats
    hostel_stats = []
    for hostel in Hostel.objects.select_related('warden').all():
        rooms = hostel.rooms.all()
        h_capacity = sum(r.capacity for r in rooms)
        h_occupied = sum(r.get_occupied_count() for r in rooms)
        h_pct = round((h_occupied / h_capacity * 100) if h_capacity > 0 else 0)
        hostel_stats.append({
            'name': hostel.name,
            'warden': hostel.warden.get_full_name() or hostel.warden.username if hostel.warden else '—',
            'capacity': h_capacity,
            'occupied': h_occupied,
            'vacant': h_capacity - h_occupied,
            'occupancy_pct': h_pct,
        })

    # Per-hostel room counts
    room_stats = []
    for hostel in Hostel.objects.all():
        rooms = hostel.rooms.all()
        r_cap = sum(r.capacity for r in rooms)
        r_occ = sum(r.get_occupied_count() for r in rooms)
        room_stats.append({
            'hostel__name': hostel.name,
            'total': rooms.count(),
            'capacity': r_cap,
            'occupied': r_occ,
            'vacant': r_cap - r_occ,
        })

    return {
        'student_count': student_count,
        'hostel_count': hostel_count,
        'warden_count': warden_count,
        'total_rooms': total_rooms,
        'total_capacity': total_capacity,
        'total_occupied': total_occupied,
        'total_vacant': total_vacant,
        'occupancy_rate': occupancy_rate,
        'occupied_rooms': occupied_rooms,
        'total_complaints': total_complaints,
        'resolved_count': resolved_count,
        'resolution_rate': resolution_rate,
        'complaints_by_status': complaints_by_status,
        'complaints_by_category': complaints_by_category,
        'recent_complaints': recent_complaints,
        'hostel_stats': hostel_stats,
        'room_stats': room_stats,
    }


@login_required
@admin_required
def admin_dashboard(request):
    context = _build_analytics_context()
    return render(request, 'dashboard/admin_dashboard.html', context)


@login_required
@admin_required
def generate_report(request):
    from django.http import HttpResponse
    from datetime import datetime
    from services.report_service import generate_analytics_pdf

    context = _build_analytics_context()
    pdf_buffer = generate_analytics_pdf(context)

    filename = f"dormcare_report_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf"
    response = HttpResponse(pdf_buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response


@login_required
@admin_required
def hostel_list(request):
    from apps.hostels.forms import HostelForm
    from django.contrib.auth.models import Group

    hostels = Hostel.objects.select_related('warden').prefetch_related('rooms').all()
    # Build occupancy stats for each hostel
    hostel_data = []
    for h in hostels:
        rooms = h.rooms.all()
        capacity = sum(r.capacity for r in rooms)
        occupied = sum(r.get_occupied_count() for r in rooms)
        pct = round((occupied / capacity * 100) if capacity > 0 else 0)
        hostel_data.append({
            'obj': h,
            'capacity': capacity,
            'occupied': occupied,
            'pct': pct,
            'room_count': rooms.count(),
        })

    warden_group = Group.objects.filter(name='Warden').first()
    wardens = warden_group.user_set.all() if warden_group else []
    form = HostelForm()
    return render(request, 'admin/hostel_list.html', {
        'hostel_data': hostel_data,
        'form': form,
        'wardens': wardens,
    })


@login_required
@admin_required
def warden_list(request):
    warden_group = Group.objects.filter(name='Warden').first()
    wardens_qs = warden_group.user_set.all() if warden_group else User.objects.none()

    warden_data = []
    for w in wardens_qs:
        hostel = Hostel.objects.filter(warden=w).first()
        active_complaints = 0
        resolved_complaints = 0
        student_count = 0
        if hostel:
            from apps.complaints.models import Complaint
            active_complaints = Complaint.objects.filter(hostel=hostel, status__in=['Pending', 'In Progress']).count()
            resolved_complaints = Complaint.objects.filter(hostel=hostel, status='Resolved').count()
            student_count = hostel.students.count()

        warden_data.append({
            'obj': w,
            'hostel': hostel,
            'student_count': student_count,
            'active_complaints': active_complaints,
            'resolved_complaints': resolved_complaints,
            'is_assigned': hostel is not None,
        })

    hostels = Hostel.objects.all()
    total_wardens = wardens_qs.count()
    assigned_count = sum(1 for w in warden_data if w['is_assigned'])

    return render(request, 'admin/warden_list.html', {
        'warden_data': warden_data,
        'hostels': hostels,
        'total_wardens': total_wardens,
        'assigned_count': assigned_count,
        'unassigned_count': total_wardens - assigned_count,
    })


@login_required
@admin_required
def student_list(request):
    filter_status = request.GET.get('status', 'all')

    qs = StudentProfile.objects.select_related('user', 'hostel', 'room').all()

    if filter_status == 'approved':
        qs = qs.filter(approved=True)
    elif filter_status == 'pending':
        qs = qs.filter(approved=False)
    elif filter_status == 'allocated':
        qs = qs.filter(approved=True, room__isnull=False)
    elif filter_status == 'unallocated':
        qs = qs.filter(approved=True, room__isnull=True)

    total = StudentProfile.objects.count()
    approved_count = StudentProfile.objects.filter(approved=True).count()
    pending_count = StudentProfile.objects.filter(approved=False).count()
    allocated_count = StudentProfile.objects.filter(approved=True, room__isnull=False).count()

    hostels = Hostel.objects.all()

    return render(request, 'admin/student_list.html', {
        'students': qs,
        'hostels': hostels,
        'filter_status': filter_status,
        'total': total,
        'approved_count': approved_count,
        'pending_count': pending_count,
        'allocated_count': allocated_count,
    })


@login_required
@admin_required
def room_list(request):
    filter_hostel = request.GET.get('hostel', '')
    filter_status = request.GET.get('status', 'all')

    qs = Room.objects.select_related('hostel').prefetch_related('students').all()
    if filter_hostel:
        qs = qs.filter(hostel_id=filter_hostel)

    rooms_data = []
    for r in qs:
        occupied = r.get_occupied_count()
        vacant = r.get_vacancy()
        if vacant == 0:
            status = 'full'
        elif occupied == 0:
            status = 'empty'
        else:
            status = 'partial'
        rooms_data.append({'obj': r, 'occupied': occupied, 'vacant': vacant, 'status': status})

    if filter_status == 'available':
        rooms_data = [r for r in rooms_data if r['vacant'] > 0]
    elif filter_status == 'full':
        rooms_data = [r for r in rooms_data if r['vacant'] == 0]
    elif filter_status == 'empty':
        rooms_data = [r for r in rooms_data if r['occupied'] == 0]

    all_rooms = Room.objects.select_related('hostel').all()
    total_rooms = all_rooms.count()
    total_capacity = sum(r.capacity for r in all_rooms)
    total_occupied = sum(r.get_occupied_count() for r in all_rooms)
    total_vacant = total_capacity - total_occupied
    full_rooms = sum(1 for r in all_rooms if r.get_vacancy() == 0)

    hostels = Hostel.objects.all()

    return render(request, 'admin/room_list.html', {
        'rooms_data': rooms_data,
        'hostels': hostels,
        'filter_hostel': filter_hostel,
        'filter_status': filter_status,
        'total_rooms': total_rooms,
        'total_capacity': total_capacity,
        'total_occupied': total_occupied,
        'total_vacant': total_vacant,
        'full_rooms': full_rooms,
        'filter_tabs': [
            ('All', 'all'),
            ('Available', 'available'),
            ('Full', 'full'),
            ('Empty', 'empty'),
        ],
    })


@login_required
@admin_required
def complaint_list(request):
    from django.db.models import Count

    filter_status = request.GET.get('status', 'all')
    filter_priority = request.GET.get('priority', 'all')
    filter_category = request.GET.get('category', 'all')

    qs = Complaint.objects.select_related('student__user', 'hostel').order_by('-created_at')
    if filter_status != 'all':
        qs = qs.filter(status=filter_status)
    if filter_priority != 'all':
        qs = qs.filter(priority=filter_priority)
    if filter_category != 'all':
        qs = qs.filter(category=filter_category)

    all_c = Complaint.objects.all()
    stats = {
        'total': all_c.count(),
        'pending': all_c.filter(status='Pending').count(),
        'in_progress': all_c.filter(status='In Progress').count(),
        'resolved': all_c.filter(status='Resolved').count(),
        'rejected': all_c.filter(status='Rejected').count(),
        'urgent': all_c.filter(priority='Urgent').count(),
    }
    category_counts = all_c.values('category').annotate(count=Count('id')).order_by('-count')

    return render(request, 'admin/complaint_list.html', {
        'complaints': qs,
        'stats': stats,
        'category_counts': category_counts,
        'filter_status': filter_status,
        'filter_priority': filter_priority,
        'filter_category': filter_category,
        'status_choices': Complaint.STATUS_CHOICES,
        'priority_choices': Complaint.PRIORITY_CHOICES,
        'category_choices': Complaint.CATEGORY_CHOICES,
    })


@login_required
@admin_required
def student_allocation(request):
    students = StudentProfile.objects.select_related('user', 'hostel', 'room').filter(approved=True, room__isnull=True)
    rooms = Room.objects.select_related('hostel').all()
    return render(request, 'admin/student_allocation.html', {'students': students, 'rooms': rooms})


# ─── Warden Views ────────────────────────────────────────────────────────────

@login_required
@warden_required
def warden_dashboard(request):
    from django.db.models import Count

    hostel = Hostel.objects.filter(warden=request.user).first()

    if hostel:
        rooms = hostel.rooms.all()
        total_rooms = rooms.count()
        total_capacity = sum(r.capacity for r in rooms)
        total_occupied = sum(r.get_occupied_count() for r in rooms)
        total_vacant = total_capacity - total_occupied
        occupancy_pct = round((total_occupied / total_capacity * 100) if total_capacity > 0 else 0)

        all_complaints = Complaint.objects.filter(hostel=hostel)
        pending_complaints = all_complaints.filter(status='Pending').count()
        inprogress_complaints = all_complaints.filter(status='In Progress').count()
        resolved_complaints = all_complaints.filter(status='Resolved').count()
        total_complaints = all_complaints.count()
        resolution_rate = round((resolved_complaints / total_complaints * 100) if total_complaints > 0 else 0)

        urgent_complaints = all_complaints.filter(priority='Urgent', status__in=['Pending', 'In Progress'])
        recent_complaints = all_complaints.select_related('student__user').order_by('-created_at')[:8]

        student_count = StudentProfile.objects.filter(hostel=hostel).count()
        approved_students = StudentProfile.objects.filter(hostel=hostel, approved=True).count()

        category_stats = (
            all_complaints.values('category')
            .annotate(count=Count('id'))
            .order_by('-count')[:5]
        )

        room_data = []
        for r in rooms:
            occ = r.get_occupied_count()
            vac = r.get_vacancy()
            room_data.append({'obj': r, 'occupied': occ, 'vacant': vac,
                               'pct': round((occ / r.capacity * 100) if r.capacity > 0 else 0)})
    else:
        total_rooms = total_capacity = total_occupied = total_vacant = occupancy_pct = 0
        pending_complaints = inprogress_complaints = resolved_complaints = total_complaints = resolution_rate = 0
        urgent_complaints = recent_complaints = []
        student_count = approved_students = 0
        category_stats = []
        room_data = []

    context = {
        'hostel': hostel,
        'warden': request.user,
        'total_rooms': total_rooms,
        'total_capacity': total_capacity,
        'total_occupied': total_occupied,
        'total_vacant': total_vacant,
        'occupancy_pct': occupancy_pct,
        'pending_complaints': pending_complaints,
        'inprogress_complaints': inprogress_complaints,
        'resolved_complaints': resolved_complaints,
        'total_complaints': total_complaints,
        'resolution_rate': resolution_rate,
        'urgent_complaints': urgent_complaints,
        'recent_complaints': recent_complaints,
        'student_count': student_count,
        'approved_students': approved_students,
        'category_stats': category_stats,
        'room_data': room_data,
    }
    return render(request, 'dashboard/warden_dashboard.html', context)


def _warden_base_context(request):
    """Shared context for warden sub-pages."""
    hostel = Hostel.objects.filter(warden=request.user).first()
    if hostel:
        pending = Complaint.objects.filter(hostel=hostel, status='Pending').count()
    else:
        pending = 0
    return hostel, pending


@login_required
@warden_required
def warden_complaints(request):
    hostel, pending_count = _warden_base_context(request)
    filter_status = request.GET.get('status', 'all')
    filter_priority = request.GET.get('priority', 'all')

    qs = Complaint.objects.filter(hostel=hostel).select_related('student__user').order_by('-created_at') if hostel else Complaint.objects.none()
    if filter_status != 'all':
        qs = qs.filter(status=filter_status)
    if filter_priority != 'all':
        qs = qs.filter(priority=filter_priority)

    if hostel:
        all_c = Complaint.objects.filter(hostel=hostel)
        stats = {
            'total': all_c.count(),
            'pending': all_c.filter(status='Pending').count(),
            'in_progress': all_c.filter(status='In Progress').count(),
            'resolved': all_c.filter(status='Resolved').count(),
            'urgent': all_c.filter(priority='Urgent', status__in=['Pending', 'In Progress']).count(),
        }
    else:
        stats = {'total': 0, 'pending': 0, 'in_progress': 0, 'resolved': 0, 'urgent': 0}

    return render(request, 'warden/complaints.html', {
        'hostel': hostel,
        'warden': request.user,
        'complaints': qs,
        'stats': stats,
        'filter_status': filter_status,
        'filter_priority': filter_priority,
        'pending_complaints': pending_count,
        'status_choices': Complaint.STATUS_CHOICES,
        'priority_choices': Complaint.PRIORITY_CHOICES,
    })

from django.http import JsonResponse
from django.views.decorators.http import require_POST

@login_required
@warden_required
@require_POST
def warden_update_complaint(request, pk):
    hostel = Hostel.objects.filter(warden=request.user).first()
    if not hostel:
        return JsonResponse({'success': False, 'error': 'No hostel assigned.'}, status=403)
        
    try:
        complaint = Complaint.objects.get(pk=pk, hostel=hostel)
    except Complaint.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Complaint not found or access denied.'}, status=404)
        
    status = request.POST.get('status')
    priority = request.POST.get('priority')
    
    updated = False
    
    if status:
        valid_statuses = [s[0] for s in Complaint.STATUS_CHOICES]
        if status in valid_statuses:
            complaint.status = status
            updated = True
            
    if priority:
        valid_priorities = [p[0] for p in Complaint.PRIORITY_CHOICES]
        if priority in valid_priorities:
            complaint.priority = priority
            updated = True
            
    if updated:
        complaint.save()
        
    return JsonResponse({'success': True, 'status': complaint.status, 'priority': complaint.priority})


@login_required
@warden_required
def warden_students(request):
    hostel, pending_count = _warden_base_context(request)
    
    if request.method == 'POST':
        form = WardenAddStudentForm(request.POST)
        if form.is_valid():
            user = User.objects.create_user(
                username=form.cleaned_data['username'],
                email=form.cleaned_data['email'],
                password=form.cleaned_data['password'],
                first_name=form.cleaned_data['first_name'],
                last_name=form.cleaned_data['last_name']
            )
            # Add to Student group
            student_group, _ = Group.objects.get_or_create(name='Student')
            user.groups.add(student_group)
            
            StudentProfile.objects.create(
                user=user,
                phone=form.cleaned_data['phone'],
                department=form.cleaned_data['department'],
                year=form.cleaned_data['year'],
                hostel=hostel,
                approved=True
            )
            return redirect('warden_students')
    else:
        form = WardenAddStudentForm()

    filter_status = request.GET.get('status', 'all')

    qs = StudentProfile.objects.filter(hostel=hostel).select_related('user', 'room') if hostel else StudentProfile.objects.none()
    if filter_status == 'approved':
        qs = qs.filter(approved=True)
    elif filter_status == 'pending':
        qs = qs.filter(approved=False)
    elif filter_status == 'allocated':
        qs = qs.filter(approved=True, room__isnull=False)
    elif filter_status == 'unallocated':
        qs = qs.filter(approved=True, room__isnull=True)

    total = qs.count() if filter_status == 'all' else StudentProfile.objects.filter(hostel=hostel).count() if hostel else 0
    approved = StudentProfile.objects.filter(hostel=hostel, approved=True).count() if hostel else 0
    pending_s = StudentProfile.objects.filter(hostel=hostel, approved=False).count() if hostel else 0

    return render(request, 'warden/students.html', {
        'hostel': hostel,
        'warden': request.user,
        'students': qs,
        'filter_status': filter_status,
        'total': total,
        'approved': approved,
        'pending_s': pending_s,
        'pending_complaints': pending_count,
        'form': form,
    })


@login_required
@warden_required
def warden_student_detail(request, pk):
    try:
        student = StudentProfile.objects.select_related('user').get(pk=pk)
        hostel = Hostel.objects.filter(warden=request.user).first()
        if student.hostel != hostel:
            return JsonResponse({'error': 'Permission denied'}, status=403)
        
        return JsonResponse({
            'id': student.id,
            'username': student.user.username,
            'first_name': student.user.first_name,
            'last_name': student.user.last_name,
            'email': student.user.email,
            'phone': student.phone,
            'department': student.department,
            'year': student.year,
        })
    except StudentProfile.DoesNotExist:
        return JsonResponse({'error': 'Not found'}, status=404)


@login_required
@warden_required
@require_POST
def warden_edit_student(request, pk):
    try:
        student = StudentProfile.objects.select_related('user').get(pk=pk)
        hostel = Hostel.objects.filter(warden=request.user).first()
        if student.hostel != hostel:
            return JsonResponse({'success': False, 'error': 'Permission denied'}, status=403)
        
        form = WardenEditStudentForm(request.POST)
        if form.is_valid():
            user = student.user
            user.first_name = form.cleaned_data['first_name']
            user.last_name = form.cleaned_data['last_name']
            user.email = form.cleaned_data['email']
            user.save()
            
            student.phone = form.cleaned_data['phone']
            student.department = form.cleaned_data['department']
            student.year = form.cleaned_data['year']
            student.save()
            
            return JsonResponse({'success': True})
        else:
            return JsonResponse({'success': False, 'errors': form.errors}, status=400)
    except StudentProfile.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Student not found'}, status=404)


@login_required
@warden_required
def warden_rooms(request):
    hostel, pending_count = _warden_base_context(request)

    rooms = []
    total_capacity = total_occupied = total_vacant = 0
    if hostel:
        for r in hostel.rooms.prefetch_related('students__user').all():
            occ = r.get_occupied_count()
            vac = r.get_vacancy()
            pct = round((occ / r.capacity * 100) if r.capacity > 0 else 0)
            status = 'full' if vac == 0 else ('empty' if occ == 0 else 'partial')
            residents = [{'id': s.id, 'name': s.user.get_full_name() or s.user.username, 'dept': s.department} for s in r.students.all()]
            rooms.append({
                'obj': r, 
                'occupied': occ, 
                'vacant': vac, 
                'pct': pct, 
                'status': status,
                'residents': residents
            })
            total_capacity += r.capacity
            total_occupied += occ
    total_vacant = total_capacity - total_occupied
    unallocated_students = StudentProfile.objects.filter(hostel=hostel, room__isnull=True, approved=True) if hostel else StudentProfile.objects.none()

    return render(request, 'warden/rooms.html', {
        'hostel': hostel,
        'warden': request.user,
        'rooms': rooms,
        'total_rooms': len(rooms),
        'total_capacity': total_capacity,
        'total_occupied': total_occupied,
        'total_vacant': total_vacant,
        'unallocated_students': unallocated_students,
        'pending_complaints': pending_count,
    })


@login_required
@warden_required
@require_POST
def warden_allocate_student(request):
    student_id = request.POST.get('student_id')
    room_id = request.POST.get('room_id')

    if not student_id or not room_id:
        return JsonResponse({'success': False, 'error': 'Missing student or room ID'}, status=400)

    try:
        student = StudentProfile.objects.get(pk=student_id)
        room = Room.objects.get(pk=room_id)

        hostel = Hostel.objects.filter(warden=request.user).first()
        if student.hostel != hostel or room.hostel != hostel:
            return JsonResponse({'success': False, 'error': 'Permission denied'}, status=403)

        allocate_room(student, room)
        return JsonResponse({'success': True})
    except (StudentProfile.DoesNotExist, Room.DoesNotExist):
        return JsonResponse({'success': False, 'error': 'Student or Room not found'}, status=404)
    except RoomAllocationError as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)


@login_required
@warden_required
@require_POST
def warden_deallocate_student(request):
    student_id = request.POST.get('student_id')

    if not student_id:
        return JsonResponse({'success': False, 'error': 'Missing student ID'}, status=400)

    try:
        student = StudentProfile.objects.select_related('hostel').get(pk=student_id)

        hostel = Hostel.objects.filter(warden=request.user).first()
        if student.hostel != hostel:
            return JsonResponse({'success': False, 'error': 'Permission denied'}, status=403)

        deallocate_room(student)
        return JsonResponse({'success': True})
    except StudentProfile.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Student not found'}, status=404)


# ─── Student Views ────────────────────────────────────────────────────────────

@login_required
@student_required
def student_dashboard(request):
    profile = getattr(request.user, 'student_profile', None)
    if not profile:
        # Handle case where user might be a student group member but lacks a profile
        return redirect('landing')

    room = profile.room
    roommates = []
    if room:
        roommates = room.students.exclude(id=profile.id).select_related('user')
    
    from django.utils import timezone
    
    complaints = Complaint.objects.filter(student=profile).order_by('-created_at')
    last_complaint = complaints.first()
    days_since = None
    if last_complaint:
        delta = timezone.now() - last_complaint.created_at
        days_since = delta.days
    
    stats = {
        'total': complaints.count(),
        'pending': complaints.filter(status='Pending').count(),
        'resolved': complaints.filter(status='Resolved').count(),
        'in_progress': complaints.filter(status='In Progress').count(),
        'days_since_last': days_since,
    }
    
    context = {
        'profile': profile,
        'room': room,
        'roommates': roommates,
        'recent_complaints': complaints[:5],
        'stats': stats,
    }
    return render(request, 'dashboard/student_dashboard.html', context)

from django.contrib import messages
from django.shortcuts import redirect
from django.contrib.auth import update_session_auth_hash

@login_required
@warden_required
def warden_my_profile(request):
    hostel = Hostel.objects.filter(warden=request.user).first()
    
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
            return redirect('warden_my_profile')
            
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        email = request.POST.get('email', '').strip()
        
        if email:
            request.user.email = email
        if first_name:
            request.user.first_name = first_name
        if last_name:
            request.user.last_name = last_name
            
        request.user.save()
        messages.success(request, 'Profile updated successfully!')
        return redirect('warden_my_profile')
        
    stats = {}
    if hostel:
        stats['total_students'] = hostel.students.count()
        stats['total_rooms'] = hostel.rooms.count()
        stats['pending_complaints'] = Complaint.objects.filter(hostel=hostel, status='Pending').count()
    
    return render(request, 'warden/profile.html', {
        'warden': request.user,
        'hostel': hostel,
        'stats': stats,
        'pending_complaints': stats.get('pending_complaints', 0)
    })
