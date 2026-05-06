from django.shortcuts import get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_POST, require_http_methods
from django.contrib.auth.decorators import login_required
from apps.accounts.decorators import admin_required
from .models import Hostel
from .forms import HostelForm
import json


@login_required
@admin_required
@require_POST
def hostel_create(request):
    form = HostelForm(request.POST)
    if form.is_valid():
        hostel = form.save()
        return JsonResponse({
            'success': True,
            'hostel': {
                'id': hostel.pk,
                'name': hostel.name,
                'location': hostel.location,
                'description': hostel.description,
                'warden': hostel.warden.get_full_name() or hostel.warden.username if hostel.warden else None,
            }
        })
    return JsonResponse({'success': False, 'errors': form.errors}, status=400)


@login_required
@admin_required
def hostel_detail(request, pk):
    hostel = get_object_or_404(Hostel, pk=pk)
    return JsonResponse({
        'id': hostel.pk,
        'name': hostel.name,
        'location': hostel.location,
        'description': hostel.description,
        'warden_id': hostel.warden_id,
    })


@login_required
@admin_required
@require_http_methods(["POST"])
def hostel_update(request, pk):
    hostel = get_object_or_404(Hostel, pk=pk)
    form = HostelForm(request.POST, instance=hostel)
    if form.is_valid():
        hostel = form.save()
        return JsonResponse({
            'success': True,
            'hostel': {
                'id': hostel.pk,
                'name': hostel.name,
                'location': hostel.location,
                'description': hostel.description,
                'warden': hostel.warden.get_full_name() or hostel.warden.username if hostel.warden else None,
            }
        })
    return JsonResponse({'success': False, 'errors': form.errors}, status=400)


@login_required
@admin_required
@require_POST
def hostel_delete(request, pk):
    hostel = get_object_or_404(Hostel, pk=pk)
    hostel.delete()
    return JsonResponse({'success': True})
