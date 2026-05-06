from django.urls import path
from . import views
from . import admin_views

urlpatterns = [
    # Student Views
    path('my-complaints/', views.student_complaint_list, name='student_complaint_list'),
    path('<int:pk>/edit/', views.student_complaint_edit, name='student_complaint_edit'),
    path('<int:pk>/delete-student/', views.student_complaint_delete, name='student_complaint_delete'),
    
    # Legacy route mapping for any existing hardcoded links
    path('submit/', views.student_complaint_list, name='submit_complaint'),
    
    # Admin CRUD
    path('<int:pk>/detail/', admin_views.complaint_detail, name='complaint_detail'),
    path('<int:pk>/status/', admin_views.complaint_update_status, name='complaint_update_status'),
    path('<int:pk>/priority/', admin_views.complaint_update_priority, name='complaint_update_priority'),
    path('<int:pk>/delete/', admin_views.complaint_delete, name='complaint_delete'),
]
