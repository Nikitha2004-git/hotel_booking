from django.db import models
from django.contrib.auth.models import User

class Room(models.Model):
    room_number = models.CharField(max_length=10)
    room_type = models.CharField(max_length=50)
    price = models.IntegerField()
    is_available = models.BooleanField(default=True)

    def __str__(self):
        return self.room_number


class Booking(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    room = models.ForeignKey(Room, on_delete=models.CASCADE)
    check_in = models.DateField()
    check_out = models.DateField()
    check_in_time = models.TimeField(default="14:00")   
    check_out_time = models.TimeField(default="12:00")
    is_paid = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.username} - {self.room.room_number}"
