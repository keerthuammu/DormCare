from django.urls import path
from . import views

urlpatterns = [
    path('create/', views.hostel_create, name='hostel_create'),
    path('<int:pk>/detail/', views.hostel_detail, name='hostel_detail'),
    path('<int:pk>/update/', views.hostel_update, name='hostel_update'),
    path('<int:pk>/delete/', views.hostel_delete, name='hostel_delete'),
]
