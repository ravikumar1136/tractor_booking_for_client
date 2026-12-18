from django import forms
from .models import Booking, Tractor


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = [
            "customer_name",
            "phone_number",
            "village",
            "work_type",
            "field_type",
            "acres",
            "date",
            "slot",
            "notes",
        ]
        widgets = {
            "customer_name": forms.TextInput(attrs={"placeholder": "Your name", "required": True}),
            "phone_number": forms.TextInput(attrs={"placeholder": "10 digit mobile number", "required": True}),
            "village": forms.TextInput(attrs={"placeholder": "Village / location", "required": True}),
            "acres": forms.NumberInput(attrs={"placeholder": "No. of acres", "step": "0.5"}),
            "date": forms.DateInput(attrs={"type": "date", "required": True}),
            "slot": forms.Select(),
            "field_type": forms.Select(),
            "work_type": forms.Select(),
            "notes": forms.Textarea(attrs={"rows": 2, "placeholder": "Any extra details (optional)"}),
        }

    def clean_phone_number(self):
        phone = self.cleaned_data["phone_number"].strip()
        digits = "".join(ch for ch in phone if ch.isdigit())
        if len(digits) < 10:
            raise forms.ValidationError("சரியான 10 digit phone number கொடுங்க.")
        return digits


class TractorForm(forms.ModelForm):
    class Meta:
        model = Tractor
        fields = [
            "name",
            "model_number",
            "photo",
            "work_types",
            "rate_per_hour",
            "rate_per_acre",
            "owner_name",
            "contact_number",
            "village",
            "is_active",
        ]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "e.g. Mahindra 575 DI", "required": True}),
            "model_number": forms.TextInput(attrs={"placeholder": "Model number (optional)"}),
            "work_types": forms.TextInput(attrs={
                "placeholder": "ploughing,leveling,harvesting (comma separated)",
                "required": True,
            }),
            "rate_per_hour": forms.NumberInput(attrs={"placeholder": "₹ per hour", "step": "1"}),
            "rate_per_acre": forms.NumberInput(attrs={"placeholder": "₹ per acre", "step": "1"}),
            "owner_name": forms.TextInput(attrs={"placeholder": "Owner name", "required": True}),
            "contact_number": forms.TextInput(attrs={"placeholder": "10 digit phone number", "required": True}),
            "village": forms.TextInput(attrs={"placeholder": "Village / location", "required": True}),
        }
