

from django.db import models
from django.contrib.auth.models import User


from django.contrib.auth.models import User


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    email = models.EmailField(max_length=254, blank=True, default='')
    phone = models.CharField(max_length=10)
    plain_password = models.CharField(max_length=128, blank=True, default='')

    def __str__(self):
        return self.user.username


# Parking Slot Model
class ParkingSlot(models.Model):

    slot_number = models.CharField(max_length=20, unique=True)

    location = models.CharField(max_length=250)

    vehicle_type = models.CharField(
        max_length=20,
        choices=[
            ('Two Wheeler', 'Two Wheeler'),
            ('Four Wheeler', 'Four Wheeler'),
        ]
    )

    price_per_hour = models.DecimalField(
        max_digits=8,
        decimal_places=2
    )

    is_available = models.BooleanField(default=True)

    def __str__(self):
        return self.slot_number


# Booking Model
class Booking(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    parking_slot = models.ForeignKey(
        ParkingSlot,
        on_delete=models.CASCADE
    )

    vehicle_number = models.CharField(max_length=20)

    start_time = models.DateTimeField()

    end_time = models.DateTimeField()

    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    status = models.CharField(
        max_length=20,
        choices=[
            ('Pending', 'Pending'),
            ('Confirmed', 'Confirmed'),
            ('Cancelled', 'Cancelled'),
            ('Completed', 'Completed'),
        ],
        default='Pending'
    )

    booking_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.parking_slot.slot_number}"


# Payment Model

class Payment(models.Model):

    booking = models.OneToOneField(
        Booking,
        on_delete=models.CASCADE
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    payment_method = models.CharField(max_length=30)

    payment_status = models.CharField(
        max_length=20,
        default='Pending'
    )


    payment_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Payment {self.id}"
