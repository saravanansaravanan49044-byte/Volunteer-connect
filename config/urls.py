
from django.contrib import admin
from django.urls import path
from core import views

urlpatterns = [
    path('admin/', admin.site.urls),

    # Login and Registration
    path('', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),

    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),

    # Profile
    path('profile/', views.profile_view, name='profile'),

    # Events
    path('events/', views.events_view, name='events'),

    # Shifts
    path('shifts/', views.shifts_view, name='shifts'),

    # Book and Withdraw Shift
    path(
        'book-shift/<int:shift_id>/',
        views.book_shift,
        name='book_shift'
    ),

    path(
        'withdraw-shift/<int:shift_id>/',
        views.withdraw_shift,
        name='withdraw_shift'
    ),

    # Attendance
    path(
        'attendance/',
        views.attendance_view,
        name='attendance'
    ),

    # Announcements
    path(
        'announcements/',
        views.announcements_view,
        name='announcements'
    ),

    # Logout
    path('logout/', views.logout_view, name='logout'),
]
