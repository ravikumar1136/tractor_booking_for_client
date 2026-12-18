from django.db import models
from django.core.exceptions import ValidationError


class Tractor(models.Model):
    """One row per tractor the owner has. Supports multiple tractors."""

    name = models.CharField(max_length=100, help_text="e.g. Mahindra 575 DI")
    model_number = models.CharField(max_length=100, blank=True)
    photo = models.ImageField(upload_to="tractors/", blank=True, null=True)

    WORK_TYPE_CHOICES = [
        ("ploughing", "Ploughing"),
        ("leveling", "Land Leveling"),
        ("harvesting", "Harvesting Support"),
        ("rotavator", "Rotavator Work"),
        ("transport", "Transport / Trolley"),
        ("other", "Other"),
    ]
    work_types = models.CharField(
        max_length=255,
        help_text="Comma separated, e.g. ploughing,leveling,harvesting",
        default="ploughing",
    )

    rate_per_hour = models.DecimalField(max_digits=8, decimal_places=2, blank=True, null=True)
    rate_per_acre = models.DecimalField(max_digits=8, decimal_places=2, blank=True, null=True)

    owner_name = models.CharField(max_length=100, default="Owner")
    contact_number = models.CharField(max_length=15)
    village = models.CharField(max_length=150)

    is_active = models.BooleanField(default=True, help_text="Uncheck to hide this tractor from the site")

    def __str__(self):
        return f"{self.name} ({self.village})"

    def work_type_list(self):
        return [w.strip() for w in self.work_types.split(",") if w.strip()]


class Booking(models.Model):
    """One booking request from a customer for a tractor on a given date/slot."""

    SLOT_CHOICES = [
        ("1pm_2pm", "1:00 PM - 2:00 PM"),
        ("2pm_3pm", "2:00 PM - 3:00 PM"),
        ("3pm_4pm", "3:00 PM - 4:00 PM"),
        ("4pm_5pm", "4:00 PM - 5:00 PM"),
        ("5pm_6pm", "5:00 PM - 6:00 PM"),
        ("6pm_7pm", "6:00 PM - 7:00 PM"),
        ("7pm_8pm", "7:00 PM - 8:00 PM"),
        ("8pm_9pm", "8:00 PM - 9:00 PM"),
        ("9pm_10pm", "9:00 PM - 10:00 PM"),
        ("10pm_11pm", "10:00 PM - 11:00 PM"),
        ("11pm_12am", "11:00 PM - 12:00 AM"),
    ]

    # This is the field-type dropdown requested: rotator vs hooks (கொக்கி)
    FIELD_TYPE_CHOICES = [
        ("rotator", "Rotator (Rotavator)"),
        ("hooks", "Hooks (கொக்கி / Cultivator)"),
    ]

    WORK_TYPE_CHOICES = Tractor.WORK_TYPE_CHOICES

    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("confirmed", "Confirmed"),
        ("cancelled", "Cancelled"),
        ("completed", "Completed"),
    ]

    tractor = models.ForeignKey(Tractor, on_delete=models.CASCADE, related_name="bookings")

    customer_name = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=15)
    village = models.CharField(max_length=150)

    work_type = models.CharField(max_length=20, choices=WORK_TYPE_CHOICES, default="ploughing")
    field_type = models.CharField(max_length=10, choices=FIELD_TYPE_CHOICES, default="rotator")
    acres = models.DecimalField(max_digits=6, decimal_places=2, blank=True, null=True)

    date = models.DateField()
    slot = models.CharField(max_length=10, choices=SLOT_CHOICES, default="1pm_2pm")

    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="pending")
    sms_sent = models.BooleanField(default=False)

    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["date", "slot"]

    def __str__(self):
        return f"{self.customer_name} - {self.tractor.name} - {self.date} ({self.get_slot_display()})"

    @staticmethod
    def slots_overlap(slot_a, slot_b):
        """full_day blocks/duplicate with everything on the same date."""
        if slot_a == "full_day" or slot_b == "full_day":
            return True
        return slot_a == slot_b

    @classmethod
    def is_available(cls, tractor_id, date, slot, exclude_id=None):
        """Bookings are unlimited: a date and slot never block another request."""
        return True

    def clean(self):
        if False:  # Same-slot bookings are allowed.
            raise ValidationError(
                "இந்த tractor அந்த date/slot ல already book ஆகிடுச்சு. வேற slot/date select பண்ணுங்க."
            )
