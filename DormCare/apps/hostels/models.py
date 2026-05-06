from django.db import models
from django.contrib.auth.models import User

class Hostel(models.Model):
    name = models.CharField(max_length=200)
    location = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    warden = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, limit_choices_to={'groups__name': 'Warden'})

    @property
    def capacity(self):
        """Total bed capacity across all rooms in this hostel."""
        return sum(r.capacity for r in self.rooms.all())

    def __str__(self):
        return self.name
