
from datetime import date
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count

from .models import (
    User, Event, Shift, ShiftSignup,
    Attendance, Announcement, AuditLog
)


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password')

    return render(request, 'core/login.html')


def register_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if password != confirm_password:
            messages.error(request, 'Passwords do not match')
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists')
            return redirect('register')

        User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        messages.success(request, 'Registration successful. Please login.')
        return redirect('login')

    return render(request, 'core/register.html')


@login_required
def dashboard(request):
    today = date.today()

    context = {
        'total_events': Event.objects.count(),
        'total_volunteers': User.objects.filter(role='volunteer').count(),
        'total_bookings': ShiftSignup.objects.count(),
        'upcoming_events': Event.objects.filter(date__gte=today).count(),
        'my_bookings': ShiftSignup.objects.filter(volunteer=request.user),
    }

    return render(request, 'core/dashboard.html', context)


@login_required
def profile_view(request):
    return render(request, 'core/profile.html')


@login_required
def events_view(request):
    events = Event.objects.all()
    return render(request, 'core/events.html', {'events': events})


@login_required
def shifts_view(request):
    shifts = Shift.objects.all()
    my_bookings = ShiftSignup.objects.filter(volunteer=request.user)

    return render(request, 'core/shifts.html', {
        'shifts': shifts,
        'my_bookings': my_bookings
    })


@login_required
def book_shift(request, shift_id):
    shift = get_object_or_404(Shift, id=shift_id)

    if ShiftSignup.objects.filter(
        volunteer=request.user, shift=shift
    ).exists():
        messages.warning(request, 'You already booked this shift!')
        return redirect('shifts')

    existing = ShiftSignup.objects.filter(volunteer=request.user)

    for booking in existing:
        if (
            shift.start_time < booking.shift.end_time
            and shift.end_time > booking.shift.start_time
        ):
            messages.error(request, 'You have a time conflict with another shift!')
            return redirect('shifts')

    if ShiftSignup.objects.filter(shift=shift).count() >= shift.capacity:
        messages.error(request, 'This shift is full!')
        return redirect('shifts')

    ShiftSignup.objects.create(
        volunteer=request.user,
        shift=shift
    )

    AuditLog.objects.create(
        user=request.user,
        action='Shift Booked'
    )

    messages.success(request, 'Shift booked successfully!')
    return redirect('shifts')


@login_required
def withdraw_shift(request, shift_id):
    signup = get_object_or_404(
        ShiftSignup,
        volunteer=request.user,
        shift_id=shift_id
    )

    AuditLog.objects.create(
        user=request.user,
        action='Shift Withdrawn'
    )

    signup.delete()

    messages.success(request, 'Shift withdrawn successfully!')
    return redirect('shifts')


# Attendance page - all logged-in users can view
@login_required
def attendance_view(request):
    attendance_records = Attendance.objects.all()

    if request.method == 'POST':
        attendance_id = request.POST.get('attendance_id')
        status = request.POST.get('status')

        attendance = get_object_or_404(
            Attendance,
            id=attendance_id
        )

        if status in ['Present', 'Absent']:
            attendance.status = status
            attendance.save()
            messages.success(request, 'Attendance updated successfully!')

        return redirect('attendance')

    return render(request, 'core/attendance.html', {
        'attendance_records': attendance_records
    })


@login_required
def announcements_view(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        message = request.POST.get('message')

        if title and message:
            Announcement.objects.create(
                title=title,
                message=message,
                created_by=request.user
            )

            AuditLog.objects.create(
                user=request.user,
                action='Announcement Published'
            )

            messages.success(request, 'Announcement published successfully!')

        return redirect('announcements')

    announcements = Announcement.objects.all().order_by('-id')

    return render(request, 'core/announcements.html', {
        'announcements': announcements
    })


@login_required
def logout_view(request):
    logout(request)
    return redirect('login')
