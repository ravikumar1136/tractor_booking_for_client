from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("tractor/<int:tractor_id>/", views.tractor_detail, name="tractor_detail"),
    path("tractor/<int:tractor_id>/check-availability/", views.check_availability, name="check_availability"),
    path("tractor/<int:tractor_id>/calendar-data/", views.calendar_data, name="calendar_data"),
    path("booking/<int:booking_id>/success/", views.booking_success, name="booking_success"),

    # Owner side
    path("owner/login/", auth_views.LoginView.as_view(template_name="bookings/owner_login.html"), name="owner_login"),
    path("owner/logout/", auth_views.LogoutView.as_view(), name="owner_logout"),
    path("owner/", views.owner_dashboard, name="owner_dashboard"),
    path("owner/booking/<int:booking_id>/confirm/", views.owner_confirm_booking, name="owner_confirm_booking"),
    path("owner/booking/<int:booking_id>/cancel/", views.owner_cancel_booking, name="owner_cancel_booking"),

    path("owner/tractors/", views.owner_tractor_list, name="owner_tractor_list"),
    path("owner/tractors/add/", views.owner_tractor_add, name="owner_tractor_add"),
    path("owner/tractors/<int:tractor_id>/edit/", views.owner_tractor_edit, name="owner_tractor_edit"),
    path("owner/tractors/<int:tractor_id>/toggle/", views.owner_tractor_toggle, name="owner_tractor_toggle"),
]
