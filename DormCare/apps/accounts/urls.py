from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from . import warden_views
from . import student_views

urlpatterns = [
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('register/', views.register_view, name='register'),
    path('profile/', views.student_my_profile, name='student_my_profile'),
    # Warden CRUD
    path('wardens/create/', warden_views.warden_create, name='warden_create'),
    path('wardens/<int:pk>/detail/', warden_views.warden_detail, name='warden_detail'),
    path('wardens/<int:pk>/update/', warden_views.warden_update, name='warden_update'),
    path('wardens/<int:pk>/delete/', warden_views.warden_delete, name='warden_delete'),
    # Student CRUD
    path('students/<int:pk>/detail/', student_views.student_detail, name='student_detail'),
    path('students/<int:pk>/update/', student_views.student_update, name='student_update'),
    path('students/<int:pk>/approve/', student_views.student_approve, name='student_approve'),
    path('students/<int:pk>/reject/', student_views.student_reject, name='student_reject'),
    path('students/<int:pk>/delete/', student_views.student_delete, name='student_delete'),
    path('hostels/<int:hostel_id>/rooms/', student_views.rooms_by_hostel, name='rooms_by_hostel'),
]
