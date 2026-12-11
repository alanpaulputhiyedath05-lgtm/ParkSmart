
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'parking_project.settings')

django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

username = os.environ.get('PARKSMART_ADMIN_USERNAME')
password = os.environ.get('PARKSMART_ADMIN_PASSWORD')

if not username or not password:
    raise Exception("Admin username or password is missing.")

user, created = User.objects.get_or_create(username=username)

user.is_staff = True
user.is_superuser = True
user.set_password(password)
user.save()

print("ParkSmart admin account is ready.")
