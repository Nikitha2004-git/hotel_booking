from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login
from .models import Room, Booking
from django.contrib import messages
from datetime import datetime
from django.core.mail import send_mail
from django.conf import settings


def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('room_list')

    return render(request, 'login.html')

def convert_to_24hr(hour, minute, ampm):
    hour = int(hour)
    minute = int(minute)
    if ampm == "PM" and hour != 12:
        hour += 12
    if ampm == "AM" and hour == 12:
        hour = 0
    return f"{hour:02d}:{minute:02d}"

@login_required
def room_list(request):
    rooms = Room.objects.filter(is_available=True)
    return render(request, 'room_list.html', {'rooms': rooms})



@login_required
def book_room(request, room_id):
    room = get_object_or_404(Room, id=room_id)

    # Define hours and minutes here
    hours = list(range(1, 13))          # 1 to 12
    minutes = ["00", "15", "30", "45"]  # quarter-hour steps

    if request.method == "POST":
        check_in = request.POST['check_in']
        check_out = request.POST['check_out']

        check_in_time = convert_to_24hr(
            request.POST['check_in_hour'],
            request.POST['check_in_minute'],
            request.POST['check_in_ampm']
        )

        check_out_time = convert_to_24hr(
            request.POST['check_out_hour'],
            request.POST['check_out_minute'],
            request.POST['check_out_ampm']
        )

        check_in_date = datetime.strptime(check_in, "%Y-%m-%d")
        check_out_date = datetime.strptime(check_out, "%Y-%m-%d")

        total_days = (check_out_date - check_in_date).days
        if total_days <= 0:
            messages.error(request, "Check-out date must be after check-in date")
            return render(request, 'book_room.html', {
                'room': room,
                'hours': hours,
                'minutes': minutes
            })

        total_price = total_days * room.price

        booking = Booking.objects.create(
            user=request.user,
            room=room,
            check_in=check_in,
            check_out=check_out,
            check_in_time=check_in_time,
            check_out_time=check_out_time,
            is_paid=False
        )

        request.session['total_price'] = total_price
        return redirect('payment', booking_id=booking.id)

    # GET request
    return render(request, 'book_room.html', {
        'room': room,
        'hours': hours,
        'minutes': minutes
    })


@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(user=request.user, is_paid=True)
    return render(request, 'my_bookings.html', {'bookings': bookings})


@login_required
def cancel_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)

    room = booking.room
    room.is_available = True
    room.save()

    booking.delete()
    return redirect('my_bookings')

@login_required
def payment(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    total_price = request.session.get('total_price', 0)

    if request.method == 'POST':
        booking.is_paid = True
        booking.room.is_available = False
        booking.room.save()
        booking.save()

        # 📧 SEND EMAIL
        subject = "Hotel Booking Confirmation"
        message = f"""
Hello {request.user.username},

Your booking is CONFIRMED 🎉

Room Number: {booking.room.room_number}
Check-in: {booking.check_in} at {booking.check_in_time}
Check-out: {booking.check_out} at {booking.check_out_time}

Total Amount Paid: ₹{total_price}

Thank you for choosing our hotel!
"""
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [request.user.email],
            fail_silently=False,
        )

        return redirect('payment_success')

    return render(request, 'payment.html', {
        'booking': booking,
        'total_price': total_price
    })



@login_required
def payment_success(request):
    return render(request, 'payment_success.html')
