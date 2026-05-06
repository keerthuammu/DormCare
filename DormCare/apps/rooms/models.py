from django.db import models
from apps.hostels.models import Hostel

class Room(models.Model):
    hostel = models.ForeignKey(Hostel, on_delete=models.CASCADE, related_name='rooms')
    room_number = models.CharField(max_length=20)
    floor = models.IntegerField()
    capacity = models.IntegerField(default=2)

    def __str__(self):
        return f"{self.room_number} - {self.hostel.name}"

    def get_occupied_count(self):
        return self.students.count()
        
    def get_vacancy(self):
        return max(0, self.capacity - self.get_occupied_count())
