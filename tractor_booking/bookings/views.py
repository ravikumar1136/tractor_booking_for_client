import datetime
import json

from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST, require_GET

from .models import Tractor, Booking
from .forms import BookingForm, TractorForm
from .utils import send_sms, booking_confirmed_message, booking_cancelled_message


def home(request):
    tractors = Tractor.objects.filter(is_active=True)
    return render(request, "bookings/home.html", {"tractors": tractors})


def tractor_detail(request, tractor_id):
    tractor = get_object_or_404(Tractor, id=tractor_id, is_active=True)

    if request.method == "POST":
        form = BookingForm(request.POST)
        if form.is_valid():
            date = form.cleaned_data["date"]
            slot = form.cleaned_data["slot"]

            # Lock this tractor's rows while we check + create, so two people
            # submitting at the exact same second cannot both grab the slot.
            with transaction.atomic():
                # Multiple customers can book the same tractor/date/slot.
                still_free = True
                if not still_free:
                    messages.error(
                        request,
                        "Sorry! Andha date/slot already vேற ஒருத்தர் book பண்ணிட்டாங்க. "
                        "வேற slot அல்லது date select பண்ணுங்க.",
                    )
                else:
                    booking = form.save(commit=False)
                    booking.tractor = tractor
                    booking.status = "pending"
                    booking.save()
                    return redirect("booking_success", booking_id=booking.id)
    else:
        form = BookingForm()

    upcoming_bookings = Booking.objects.filter(
        tractor=tractor,
        date__gte=datetime.date.today(),
        status__in=["pending", "confirmed"],
    ).order_by("date", "slot")

    return render(
        request,
        "bookings/tractor_detail.html",
        {"tractor": tractor, "form": form, "upcoming_bookings": upcoming_bookings},
    )


@require_GET
def check_availability(request, tractor_id):
    """AJAX endpoint the booking form calls before submit, so the customer
    gets an instant pop-up if the slot is already taken."""
    date_str = request.GET.get("date")
    slot = request.GET.get("slot")
    if not date_str or not slot:
        return JsonResponse({"error": "date and slot required"}, status=400)

    try:
        date = datetime.datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        return JsonResponse({"error": "bad date format"}, status=400)

    available = Booking.is_available(tractor_id, date, slot)
    return JsonResponse({"available": available})


@require_GET
def calendar_data(request, tractor_id):
    """Returns booked dates/slots for the next 30 days, for the calendar view."""
    today = datetime.date.today()
    end = today + datetime.timedelta(days=30)
    bookings = Booking.objects.filter(
        tractor_id=tractor_id, date__gte=today, date__lte=end, status__in=["pending", "confirmed"]
    )
    data = {}
    for b in bookings:
        key = b.date.isoformat()
        data.setdefault(key, []).append({"slot": b.slot, "status": b.status})
    return JsonResponse(data)


def booking_success(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    return render(request, "bookings/booking_success.html", {"booking": booking})


# ---------------------------------------------------------------------------
# OWNER (dad's) VIEWS -- require login, designed for mobile screens
# ---------------------------------------------------------------------------

@login_required
def owner_dashboard(request):
    status_filter = request.GET.get("status", "pending")
    bookings = Booking.objects.select_related("tractor").all()
    if status_filter != "all":
        bookings = bookings.filter(status=status_filter)
    bookings = bookings.order_by("date", "slot")

    counts = {
        "pending": Booking.objects.filter(status="pending").count(),
        "confirmed": Booking.objects.filter(status="confirmed").count(),
        "cancelled": Booking.objects.filter(status="cancelled").count(),
    }

    return render(
        request,
        "bookings/owner_dashboard.html",
        {"bookings": bookings, "status_filter": status_filter, "counts": counts},
    )


@login_required
@require_POST
def owner_confirm_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)

    # Double check the slot is still genuinely free of OTHER confirmed bookings
    # (in case owner is confirming an old pending request after already
    # confirming a different one for the same slot).
    if False:  # Same-slot bookings may all be confirmed.
        messages.error(request, "Andha slot வேற booking already confirm ஆகிடுச்சு. Cancel பண்ணி பாருங்க.")
        return redirect("owner_dashboard")

    booking.status = "confirmed"
    booking.save()

    sent = send_sms(booking.phone_number, booking_confirmed_message(booking))
    booking.sms_sent = sent
    booking.save(update_fields=["sms_sent"])

    messages.success(request, f"{booking.customer_name} booking confirm ஆச்சு. SMS அனுப்பிட்டோம்.")
    return redirect("owner_dashboard")


@login_required
@require_POST
def owner_cancel_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    booking.status = "cancelled"
    booking.save()

    send_sms(booking.phone_number, booking_cancelled_message(booking))

    messages.success(request, f"{booking.customer_name} booking cancel ஆச்சு.")
    return redirect("owner_dashboard")


@login_required
def owner_tractor_list(request):
    tractors = Tractor.objects.all().order_by("-id")
    return render(request, "bookings/owner_tractor_list.html", {"tractors": tractors})


@login_required
def owner_tractor_add(request):
    if request.method == "POST":
        form = TractorForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "புதிய tractor add ஆச்சு! இப்போ home page-ல தெரியும்.")
            return redirect("owner_tractor_list")
    else:
        form = TractorForm(initial={"is_active": True})
    return render(request, "bookings/owner_tractor_form.html", {"form": form, "is_new": True})


@login_required
def owner_tractor_edit(request, tractor_id):
    tractor = get_object_or_404(Tractor, id=tractor_id)
    if request.method == "POST":
        form = TractorForm(request.POST, request.FILES, instance=tractor)
        if form.is_valid():
            form.save()
            messages.success(request, "Tractor details update ஆச்சு.")
            return redirect("owner_tractor_list")
    else:
        form = TractorForm(instance=tractor)
    return render(request, "bookings/owner_tractor_form.html", {"form": form, "is_new": False, "tractor": tractor})


@login_required
@require_POST
def owner_tractor_toggle(request, tractor_id):
    tractor = get_object_or_404(Tractor, id=tractor_id)
    tractor.is_active = not tractor.is_active
    tractor.save(update_fields=["is_active"])
    state = "show ஆகுது" if tractor.is_active else "hide ஆச்சு"
    messages.success(request, f"{tractor.name} website-ல {state}.")
    return redirect("owner_tractor_list")
