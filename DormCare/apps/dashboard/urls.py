from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard_redirect, name='dashboard'),
    path('admin/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/report/', views.generate_report, name='generate_report'),
    path('admin/hostels/', views.hostel_list, name='hostel_list'),
    path('admin/wardens/', views.warden_list, name='warden_list'),
    path('admin/students/', views.student_list, name='student_list'),
    path('admin/rooms/', views.room_list, name='room_list'),
    path('admin/complaints/', views.complaint_list, name='complaint_list'),
    path('admin/allocation/', views.student_allocation, name='student_allocation'),
    path('warden/', views.warden_dashboard, name='warden_dashboard'),
    path('warden/profile/', views.warden_my_profile, name='warden_my_profile'),
    path('warden/complaints/', views.warden_complaints, name='warden_complaints'),
    path('warden/complaints/<int:pk>/update/', views.warden_update_complaint, name='warden_update_complaint'),
    path('warden/students/', views.warden_students, name='warden_students'),
    path('warden/students/detail/<int:pk>/', views.warden_student_detail, name='warden_student_detail'),
    path('warden/students/edit/<int:pk>/', views.warden_edit_student, name='warden_edit_student'),
    path('warden/rooms/', views.warden_rooms, name='warden_rooms'),
    path('warden/rooms/allocate/', views.warden_allocate_student, name='warden_allocate_student'),
    path('warden/rooms/deallocate/', views.warden_deallocate_student, name='warden_deallocate_student'),
    path('student/', views.student_dashboard, name='student_dashboard'),
]
