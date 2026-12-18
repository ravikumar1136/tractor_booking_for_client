from django.contrib import admin
from .models import Tractor, Booking


@admin.register(Tractor)
class TractorAdmin(admin.ModelAdmin):
    list_display = ("name", "village", "contact_number", "is_active")


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("customer_name", "tractor", "date", "slot", "status", "created_at")
    list_filter = ("status", "date", "tractor")
    search_fields = ("customer_name", "phone_number", "village")
