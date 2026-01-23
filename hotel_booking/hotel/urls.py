from django.urls import path
from django.contrib.auth.views import LogoutView
from . import views

urlpatterns = [
    path('', views.login_view, name='login'),   # 👈 THIS LINE
    path('rooms/', views.room_list, name='room_list'),
    path('book/<int:room_id>/', views.book_room, name='book_room'),
    path('my-bookings/', views.my_bookings, name='my_bookings'),
    path('cancel/<int:booking_id>/', views.cancel_booking, name='cancel_booking'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('payment/', views.payment, name='payment'),
    path('payment/<int:booking_id>/', views.payment, name='payment'),
    path('payment-success/', views.payment_success, name='payment_success'),
]
