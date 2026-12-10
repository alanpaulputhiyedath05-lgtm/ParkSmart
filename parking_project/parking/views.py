
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.utils import timezone
from .models import UserProfile, ParkingSlot, Booking
from .models import Payment



# Home Page
def home(request):
    return render(request, 'home.html')


# Registration

from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib import messages
from .models import UserProfile



def register(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if not username or not email or not phone or not password or not confirm_password:
            messages.error(request, 'All fields are required')

        elif password != confirm_password:
            messages.error(request, 'Passwords do not match')

        elif len(phone) != 10 or not phone.isdigit():
            messages.error(request, 'Enter a valid 10-digit phone number')

        elif User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists')

        elif User.objects.filter(email=email).exists():
            messages.error(request, 'Email already exists')

        else:
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password
            )

            UserProfile.objects.create(
    user=user,
    email=email,
    phone=phone,
    plain_password=password
)
            messages.success(request, 'Registration successful')
            return redirect('login')

    return render(request, 'register.html')



# Login


def user_login(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        try:
            user = User.objects.get(username=username)

            if user.is_staff:
                # Django admin/superuser login
                password_valid = user.check_password(password)

            else:
                # Normal user plain-text password comparison
                profile = UserProfile.objects.get(user=user)
                password_valid = profile.plain_password == password

            if password_valid:

                login(
                    request,
                    user,
                    backend='django.contrib.auth.backends.ModelBackend'
                )

                if user.is_staff:
                    return redirect('admin_home')
                else:
                    return redirect('user_home')

            else:
                messages.error(request, 'Invalid username or password')

        except (User.DoesNotExist, UserProfile.DoesNotExist):
            messages.error(request, 'Invalid username or password')

    return render(request, 'login.html')




# User Dashboard




@login_required(login_url='login')
def user_home(request):

    slots = ParkingSlot.objects.all().order_by('slot_number')

    current_time = timezone.now()

    for slot in slots:

        # Check currently occupied booking
        active_booking = Booking.objects.filter(
            parking_slot=slot,
            status__in=['Pending', 'Confirmed'],
            start_time__lte=current_time,
            end_time__gt=current_time
        ).exists()

        # Check future booking
        future_booking = Booking.objects.filter(
            parking_slot=slot,
            status__in=['Pending', 'Confirmed'],
            start_time__gt=current_time,
            end_time__gt=current_time
        ).exists()

        slot.currently_occupied = active_booking

        slot.is_reserved = future_booking and not active_booking

        slot.is_available_now = (
            not active_booking and not future_booking
        )

    two_wheeler_slots = [
        slot for slot in slots
        if slot.vehicle_type == 'Two Wheeler'
    ]

    four_wheeler_slots = [
        slot for slot in slots
        if slot.vehicle_type == 'Four Wheeler'
    ]

    total_slots = len(slots)

    available_slots = sum(
        1 for slot in slots if slot.is_available_now
    )

    reserved_slots = sum(
        1 for slot in slots if slot.is_reserved
    )

    occupied_slots = sum(
        1 for slot in slots if slot.currently_occupied
    )

    context = {
        'username': request.user.username,
        'slots': slots,
        'two_wheeler_slots': two_wheeler_slots,
        'four_wheeler_slots': four_wheeler_slots,
        'total_slots': total_slots,
        'available_slots': available_slots,
        'reserved_slots': reserved_slots,
        'occupied_slots': occupied_slots,
    }

    return render(request, 'User/user_home.html', context)







from django.utils import timezone





@login_required(login_url='login')
def book_slot(request, id):

    # Get the selected parking slot
    slot = get_object_or_404(ParkingSlot, id=id)

    if request.method == 'POST':

        vehicle_number = request.POST.get('vehicle_number')
        start_time = request.POST.get('start_time')
        end_time = request.POST.get('end_time')

        if not vehicle_number or not start_time or not end_time:
            messages.error(request, 'All fields are required.')

        else:
            from datetime import datetime
            from decimal import Decimal

            try:
                start = datetime.fromisoformat(start_time)
                end = datetime.fromisoformat(end_time)

                if timezone.is_naive(start):
                    start = timezone.make_aware(start)

                if timezone.is_naive(end):
                    end = timezone.make_aware(end)

                if start < timezone.now():
                    messages.error(request, 'Start time cannot be in the past.')

                elif end <= start:
                    messages.error(request, 'End time must be after start time.')

                else:
                    # Check whether the slot is already booked
                    existing_booking = Booking.objects.filter(
                        parking_slot=slot,
                        status__in=['Pending', 'Confirmed'],
                        start_time__lt=end,
                        end_time__gt=start
                    ).exists()

                    if existing_booking:
                        messages.error(
                            request,
                            'This slot is already booked for the selected time.'
                        )

                    else:
                        # Calculate parking duration and amount
                        duration = Decimal(
                            str((end - start).total_seconds() / 3600)
                        )

                        amount = duration * slot.price_per_hour

                        # Save the booking
                        Booking.objects.create(
                            user=request.user,
                            parking_slot=slot,
                            vehicle_number=vehicle_number,
                            start_time=start,
                            end_time=end,
                            total_amount=amount,
                            status='Confirmed'
                        )

                        messages.success(
                            request,
                            'Parking slot booked successfully!'
                        )

                        return redirect('my_bookings')

            except ValueError:
                messages.error(request, 'Please enter a valid date and time.')

    return render(request, 'User/book_slot.html', {'slot': slot})




@login_required(login_url='login')
def my_bookings(request):

    bookings = Booking.objects.filter(
        user=request.user
    ).order_by('-booking_date')

    return render(
        request,
        'User/my_bookings.html',
        {'bookings': bookings}
    )



# Payment Page



@login_required(login_url='login')
def make_payment(request, booking_id):

    booking = get_object_or_404(
        Booking,
        id=booking_id,
        user=request.user
    )

    payment = Payment.objects.filter(
        booking=booking
    ).first()

    if payment and payment.payment_status == 'Completed':
        messages.info(request, 'Payment already completed.')
        return redirect('my_bookings')

    if request.method == 'POST':

        payment_method = request.POST.get('payment_method')

        if payment_method == 'Cash':

            if payment:
                payment.payment_method = 'Cash'
                payment.payment_status = 'Pending'
                payment.save()
            else:
                Payment.objects.create(
                    booking=booking,
                    amount=booking.total_amount,
                    payment_method='Cash',
                    payment_status='Pending'
                )

            messages.success(request, 'Please pay at the parking counter.')
            return redirect('payment_success', booking_id=booking.id)

        elif payment_method == 'Card':

            if payment:
                payment.payment_method = 'Card'
                payment.payment_status = 'Completed'
                payment.save()
            else:
                Payment.objects.create(
                    booking=booking,
                    amount=booking.total_amount,
                    payment_method='Card',
                    payment_status='Completed'
                )

            messages.success(request, 'Demo card payment completed successfully!')
            return redirect('payment_success', booking_id=booking.id)

        else:
            messages.error(request, 'Please select a payment method.')

    return render(
        request,
        'User/payment.html',
        {'booking': booking}
    )



# Payment Success Page

@login_required(login_url='login')
def payment_success(request, booking_id):

    booking = get_object_or_404(
        Booking,
        id=booking_id,
        user=request.user
    )

    payment = get_object_or_404(
        Payment,
        booking=booking
    )

    # Check the actual payment status
    if payment.payment_status == 'Completed':
        messages.success(request, 'Payment completed successfully!')

    elif payment.payment_method == 'Cash':
        messages.info(request, 'Please pay at the parking counter.')

    else:
        messages.warning(request, 'Your payment is still pending.')

    return render(
        request,
        'User/payment_success.html',
        {
            'booking': booking,
            'payment': payment
        }
    )






# ---------------Admin------------------------------------

# Check whether the logged-in user is an admin
def admin_check(user):
    return user.is_authenticated and user.is_staff


# Admin Dashboard

@user_passes_test(admin_check, login_url='login')
def admin_home(request):

    total_slots = ParkingSlot.objects.count()

    available_slots = ParkingSlot.objects.filter(
        is_available=True
    ).count()

    occupied_slots = ParkingSlot.objects.filter(
        is_available=False
    ).count()

    total_bookings = Booking.objects.count()

    total_users = User.objects.filter(
        is_staff=False,
        is_superuser=False
    ).count()

    total_payments = Payment.objects.count()

    context = {
        'total_slots': total_slots,
        'available_slots': available_slots,
        'occupied_slots': occupied_slots,
        'total_bookings': total_bookings,
        'total_users': total_users,
        'total_payments': total_payments,
    }

    return render(request, 'Admin/admin_home.html', context)



# Add Parking Slot
@user_passes_test(admin_check, login_url='login')
def add_slot(request):

    if request.method == 'POST':

        slot_number = request.POST.get('slot_number')
        location = request.POST.get('location')
        vehicle_type = request.POST.get('vehicle_type')
        price = request.POST.get('price_per_hour')

        if ParkingSlot.objects.filter(slot_number=slot_number).exists():

            messages.error(request, 'Slot number already exists')

        else:

            ParkingSlot.objects.create(
                slot_number=slot_number,
                location=location,
                vehicle_type=vehicle_type,
                price_per_hour=price
            )

            messages.success(request, 'Parking slot added successfully')

            return redirect('manage_slots')

    return render(request, 'Admin/add_slot.html')


# Manage Parking Slots
@user_passes_test(admin_check, login_url='login')
def manage_slots(request):

    slots = ParkingSlot.objects.all().order_by('slot_number')

    return render(
        request,
        'Admin/manage_slots.html',
        {'slots': slots}
    )


# Edit Parking Slot
@user_passes_test(admin_check, login_url='login')
def edit_slot(request, id):

    slot = ParkingSlot.objects.get(id=id)

    if request.method == 'POST':

        slot_number = request.POST.get('slot_number')
        location = request.POST.get('location')
        vehicle_type = request.POST.get('vehicle_type')
        price = request.POST.get('price_per_hour')

        if ParkingSlot.objects.filter(
            slot_number=slot_number
        ).exclude(id=id).exists():

            messages.error(request, 'Slot number already exists')

        else:

            slot.slot_number = slot_number
            slot.location = location
            slot.vehicle_type = vehicle_type
            slot.price_per_hour = price

            slot.save()

            messages.success(request, 'Parking slot updated successfully')

            return redirect('manage_slots')

    return render(
        request,
        'Admin/edit_slot.html',
        {'slot': slot}
    )


# Delete Parking Slot
@user_passes_test(admin_check, login_url='login')
def delete_slot(request, id):

    if request.method == 'POST':

        slot = ParkingSlot.objects.get(id=id)
        slot.delete()

        messages.success(request, 'Parking slot deleted successfully')

    return redirect('manage_slots')

# Admin Booking Management

# View all user bookings
@user_passes_test(admin_check, login_url='login')
def admin_bookings(request):

    bookings = Booking.objects.select_related(
        'user',
        'parking_slot'
    ).all().order_by('-booking_date')

    return render(
        request,
        'Admin/admin_bookings.html',
        {'bookings': bookings}
    )


# Update Booking Status
@user_passes_test(admin_check, login_url='login')
def update_booking_status(request, id):

    if request.method == 'POST':

        booking = get_object_or_404(Booking, id=id)

        new_status = request.POST.get('status')

        allowed_statuses = [
            'Pending',
            'Confirmed',
            'Cancelled',
            'Completed'
        ]

        if new_status not in allowed_statuses:
            messages.error(request, 'Invalid booking status.')
            return redirect('admin_bookings')

        booking.status = new_status
        booking.save()

        # Make the slot available if booking is cancelled or completed
        if new_status in ['Cancelled', 'Completed']:
            booking.parking_slot.is_available = True

        else:
            booking.parking_slot.is_available = False

        booking.parking_slot.save()

        messages.success(
            request,
            'Booking status updated successfully!'
        )

    return redirect('admin_bookings')


# ---------------- Admin User Management ----------------

# View all registered users
@user_passes_test(admin_check, login_url='login')
def admin_users(request):

    users = User.objects.filter(
        is_staff=False,
        is_superuser=False
    ).select_related('userprofile').order_by('-date_joined')

    return render(
        request,
        'Admin/admin_users.html',
        {'users': users}
    )


# View individual user booking history
@user_passes_test(admin_check, login_url='login')
def admin_user_bookings(request, id):

    user = get_object_or_404(
        User,
        id=id,
        is_staff=False,
        is_superuser=False
    )

    bookings = Booking.objects.filter(
        user=user
    ).select_related('parking_slot').order_by('-booking_date')

    return render(
        request,
        'Admin/admin_user_bookings.html',
        {
            'selected_user': user,
            'bookings': bookings
        }
    )


# Delete a registered user
@user_passes_test(admin_check, login_url='login')
def delete_user(request, id):

    if request.method == 'POST':

        user = get_object_or_404(
            User,
            id=id,
            is_staff=False,
            is_superuser=False
        )

        username = user.username
        user.delete()

        messages.success(
            request,
            f'User {username} deleted successfully!'
        )

    return redirect('admin_users')

# ---------------- Admin Payment Management ----------------

@user_passes_test(admin_check, login_url='login')
def admin_payments(request):

    payments = Payment.objects.select_related(
        'booking',
        'booking__user',
        'booking__parking_slot'
    ).order_by('-payment_date')

    return render(
        request,
        'Admin/admin_payments.html',
        {'payments': payments}
    )

# ---------------- User Profile ----------------

@login_required(login_url='login')
def user_profile(request):

    user = request.user

    profile = UserProfile.objects.get(user=user)

    context = {
        'profile': profile,
        'user': user,
    }

    return render(request, 'User/user_profile.html', context)


# ---------------- Edit User Profile ----------------

@login_required(login_url='login')
@login_required(login_url='login')
def edit_profile(request):

    user = request.user

    profile, created = UserProfile.objects.get_or_create(
        user=user,
        defaults={
            'email': user.email,
            'phone': '',
        }
    )

    if request.method == 'POST':

        username = request.POST.get('username')
        email = request.POST.get('email')
        phone = request.POST.get('phone')

        # Check whether username is already used
        if User.objects.filter(username=username).exclude(id=user.id).exists():
            messages.error(request, 'This username is already taken!')

            return render(request, 'User/edit_profile.html', {
                'user': user,
                'profile': profile,
            })

        # Update User details
        user.username = username
        user.email = email
        user.save()

        # Update UserProfile details
        profile.email = email
        profile.phone = phone
        profile.save()

        messages.success(request, 'Profile updated successfully!')

        return redirect('user_profile')

    context = {
        'user': user,
        'profile': profile,
    }

    return render(request, 'User/edit_profile.html', context)



# Logout
def user_logout(request):
    logout(request)
    return redirect('login')
