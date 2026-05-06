from django.contrib import admin
from .models import Complaint

@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display = ('title', 'student', 'hostel', 'category', 'priority', 'status', 'created_at')
    list_filter = ('status', 'priority', 'category', 'hostel', 'created_at')
    search_fields = ('title', 'description', 'student__user__username')
