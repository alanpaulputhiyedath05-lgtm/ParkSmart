
from django.contrib import admin
from .models import ParkingSlot, Booking, Payment

admin.site.register(ParkingSlot)
admin.site.register(Booking)
admin.site.register(Payment)
