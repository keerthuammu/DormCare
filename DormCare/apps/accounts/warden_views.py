from django.http import JsonResponse
from django.contrib.auth.models import User, Group
from django.contrib.auth.decorators import login_required
from apps.accounts.decorators import admin_required
from django.views.decorators.http import require_POST, require_http_methods
from apps.hostels.models import Hostel


def _get_warden_group():
    group, _ = Group.objects.get_or_create(name='Warden')
    return group


@login_required
@admin_required
@require_POST
def warden_create(request):
    username = request.POST.get('username', '').strip()
    email = request.POST.get('email', '').strip()
    first_name = request.POST.get('first_name', '').strip()
    last_name = request.POST.get('last_name', '').strip()
    password = request.POST.get('password', '').strip()
    phone = request.POST.get('phone', '').strip()
    hostel_id = request.POST.get('hostel', '').strip()

    errors = {}
    if not username:
        errors['username'] = ['Username is required.']
    elif User.objects.filter(username=username).exists():
        errors['username'] = ['A user with that username already exists.']
    if not email:
        errors['email'] = ['Email is required.']
    elif User.objects.filter(email=email).exists():
        errors['email'] = ['A user with that email already exists.']
    if not password or len(password) < 6:
        errors['password'] = ['Password must be at least 6 characters.']

    if errors:
        return JsonResponse({'success': False, 'errors': errors}, status=400)

    user = User.objects.create_user(
        username=username, email=email,
        password=password,
        first_name=first_name, last_name=last_name,
    )
    group = _get_warden_group()
    user.groups.add(group)

    # Assign to hostel if given
    if hostel_id:
        try:
            hostel = Hostel.objects.get(pk=hostel_id)
            hostel.warden = user
            hostel.save()
        except Hostel.DoesNotExist:
            pass

    return JsonResponse({
        'success': True,
        'warden': {
            'id': user.pk,
            'name': user.get_full_name() or user.username,
            'username': user.username,
            'email': user.email,
        }
    })


@login_required
@admin_required
def warden_detail(request, pk):
    try:
        user = User.objects.get(pk=pk, groups__name='Warden')
    except User.DoesNotExist:
        return JsonResponse({'error': 'Not found'}, status=404)

    hostel = Hostel.objects.filter(warden=user).first()
    return JsonResponse({
        'id': user.pk,
        'username': user.username,
        'email': user.email,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'hostel_id': hostel.pk if hostel else None,
    })


@login_required
@admin_required
@require_http_methods(["POST"])
def warden_update(request, pk):
    try:
        user = User.objects.get(pk=pk)
    except User.DoesNotExist:
        return JsonResponse({'error': 'Not found'}, status=404)

    first_name = request.POST.get('first_name', '').strip()
    last_name = request.POST.get('last_name', '').strip()
    email = request.POST.get('email', '').strip()
    phone = request.POST.get('phone', '').strip()
    hostel_id = request.POST.get('hostel', '').strip()
    new_password = request.POST.get('password', '').strip()

    errors = {}
    if not email:
        errors['email'] = ['Email is required.']
    elif User.objects.filter(email=email).exclude(pk=pk).exists():
        errors['email'] = ['A user with that email already exists.']
    if new_password and len(new_password) < 6:
        errors['password'] = ['Password must be at least 6 characters.']

    if errors:
        return JsonResponse({'success': False, 'errors': errors}, status=400)

    user.first_name = first_name
    user.last_name = last_name
    user.email = email
    if new_password:
        user.set_password(new_password)
    user.save()

    # Update hostel assignment — first unassign this warden from any current hostel
    Hostel.objects.filter(warden=user).update(warden=None)
    if hostel_id:
        try:
            hostel = Hostel.objects.get(pk=hostel_id)
            hostel.warden = user
            hostel.save()
        except Hostel.DoesNotExist:
            pass

    return JsonResponse({
        'success': True,
        'warden': {
            'id': user.pk,
            'name': user.get_full_name() or user.username,
            'email': user.email,
        }
    })


@login_required
@admin_required
@require_POST
def warden_delete(request, pk):
    try:
        user = User.objects.get(pk=pk, groups__name='Warden')
    except User.DoesNotExist:
        return JsonResponse({'error': 'Not found'}, status=404)

    # Unassign from hostels first
    Hostel.objects.filter(warden=user).update(warden=None)
    user.delete()
    return JsonResponse({'success': True})
