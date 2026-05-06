from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('apps.accounts.urls')),
    path('dashboard/', include('apps.dashboard.urls')),
    path('hostels/', include('apps.hostels.urls')),
    path('rooms/', include('apps.rooms.urls')),
    path('complaints/', include('apps.complaints.urls')),
    path('', TemplateView.as_view(template_name='landing.html'), name='landing'),
]
