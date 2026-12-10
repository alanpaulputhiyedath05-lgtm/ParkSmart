
from django.urls import path
from . import views

urlpatterns = [

    # Home
    path('', views.home, name='home'),

    # User
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('user_home/', views.user_home, name='user_home'),
    path('my_bookings/', views.my_bookings, name='my_bookings'),
    path('book_slot/<int:id>/', views.book_slot, name='book_slot'),
    path('make_payment/<int:booking_id>/',views.make_payment,name='make_payment'),
    path('payment_success/<int:booking_id>/',views.payment_success,name='payment_success'),

    # Admin
    path('admin_home/', views.admin_home, name='admin_home'),
    path('add_slot/', views.add_slot, name='add_slot'),
    path('manage_slots/', views.manage_slots, name='manage_slots'),
    path('edit_slot/<int:id>/', views.edit_slot, name='edit_slot'),
    path('delete_slot/<int:id>/', views.delete_slot, name='delete_slot'),
    path('admin_bookings/', views.admin_bookings, name='admin_bookings'),
    path('update_booking_status/<int:id>/', views.update_booking_status, name='update_booking_status'),
    path('admin_users/', views.admin_users, name='admin_users'),
    path('admin_user_bookings/<int:id>/', views.admin_user_bookings, name='admin_user_bookings'),
    path('delete_user/<int:id>/', views.delete_user, name='delete_user'),
    path('admin_payments/', views.admin_payments, name='admin_payments'),
    path('user_profile/', views.user_profile, name='user_profile'),
    path('edit_profile/', views.edit_profile, name='edit_profile'),


]
