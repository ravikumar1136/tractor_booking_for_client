"""
SMS sending helper.

Right now SMS_PROVIDER = "console" in settings.py, so messages just get
printed to your terminal/log -- good for testing without spending money.

For real SMS, configure the provider credentials as environment variables;
they are deliberately not stored in the source code.
"""

import json
import logging
from urllib import request as urlrequest
from urllib.error import HTTPError
from urllib.parse import urlencode
from django.conf import settings

logger = logging.getLogger(__name__)


def send_sms(phone_number, message):
    provider = getattr(settings, "SMS_PROVIDER", "console")

    if provider == "console":
        # Just log it -- useful while developing/testing.
        logger.info("SMS to %s: %s", phone_number, message)
        print(f"[SMS to {phone_number}]: {message}")
        return True

    if provider == "fast2sms":
        api_key = settings.SMS_API_KEY.strip()
        if not api_key:
            logger.error("Fast2SMS is selected but SMS_API_KEY is not configured")
            return False
        if not api_key.isascii():
            logger.error(
                "Fast2SMS API key is invalid. Copy the English letters/numbers key "
                "from the Fast2SMS Dev API page; do not use placeholder text."
            )
            return False
        try:
            # Fast2SMS documents Quick SMS with these query parameters. Using
            # GET also avoids the API treating a JSON body as an empty request.
            query = urlencode(
                {"route": "q", "message": message, "numbers": phone_number}
            )
            sms_request = urlrequest.Request(
                f"https://www.fast2sms.com/dev/bulkV2?{query}",
                headers={"authorization": api_key},
            )
            with urlrequest.urlopen(sms_request, timeout=10) as response:
                response_data = json.loads(response.read().decode("utf-8"))
                response_ok = 200 <= response.status < 300
            if not response_ok or not response_data.get("return", False):
                logger.error("Fast2SMS rejected SMS: %s", response_data)
                return False
            return True
        except HTTPError as error:
            error_body = error.read().decode("utf-8", errors="replace")
            logger.error("Fast2SMS rejected SMS (HTTP %s): %s", error.code, error_body)
            return False
        except Exception:
            logger.exception("Fast2SMS send failed")
            return False

    if provider == "twilio":
        try:
            from twilio.rest import Client
            client = Client(settings.SMS_API_KEY, settings.SMS_AUTH_TOKEN)
            client.messages.create(
                body=message,
                from_=settings.SMS_SENDER_ID,
                to=phone_number,
            )
            return True
        except Exception:
            logger.exception("Twilio send failed")
            return False

    logger.warning("Unknown SMS_PROVIDER '%s' -- message not sent", provider)
    return False


def booking_confirmed_message(booking):
    return (
        f"Vanakkam {booking.customer_name}, unga tractor booking "
        f"({booking.date.strftime('%d-%m-%Y')}, {booking.get_slot_display()}) "
        f"CONFIRM aagiduchu. Tractor: {booking.tractor.name}. "
        f"Contact: {booking.tractor.contact_number}"
    )


def booking_cancelled_message(booking):
    return (
        f"Vanakkam {booking.customer_name}, unga tractor booking "
        f"({booking.date.strftime('%d-%m-%Y')}, {booking.get_slot_display()}) "
        f"cancel pannitanga. Sorry for the inconvenience. "
        f"Contact: {booking.tractor.contact_number}"
    )
