from django.contrib import admin
from .models import Room

@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('room_number', 'hostel', 'floor', 'capacity', 'get_vacancy')
    list_filter = ('hostel', 'floor')
    search_fields = ('room_number',)
