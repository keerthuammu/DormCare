from django.contrib import admin
from .models import StudentProfile

@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'department', 'year', 'hostel', 'room', 'approved')
    list_filter = ('approved', 'year', 'hostel')
    search_fields = ('user__username', 'user__first_name', 'user__last_name', 'phone')
