import json
import logging
import urllib.error
import urllib.request

from django.conf import settings

logger = logging.getLogger(__name__)

SMSIR_VERIFY_URL = "https://api.sms.ir/v1/send/verify"


class SMSError(Exception):
    pass


def send_otp(phone: str, code: str) -> None:
    """Send a 5-digit OTP via SMS.ir Verify API; falls back to logging in DEBUG when unconfigured."""
    api_key = settings.SMSIR_API_KEY
    template_id = settings.SMSIR_OTP_TEMPLATE_ID
    if not api_key or not template_id:
        if settings.DEBUG:
            logger.warning("OTP SMS to %s: %s (SMSIR_API_KEY/SMSIR_OTP_TEMPLATE_ID not set)", phone, code)
            return
        raise SMSError("SMS.ir is not configured.")

    body = json.dumps({
        "mobile": phone,
        "templateId": template_id,
        "parameters": [{"name": settings.SMSIR_OTP_PARAM_NAME, "value": code}],
    }).encode()
    req = urllib.request.Request(
        SMSIR_VERIFY_URL,
        data=body,
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
            "x-api-key": api_key,
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.load(resp)
    except urllib.error.HTTPError as exc:
        try:
            data = json.loads(exc.read())
        except ValueError:
            raise SMSError(f"SMS.ir HTTP {exc.code}") from exc
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        raise SMSError(f"SMS.ir unreachable: {exc}") from exc

    if data.get("status") != 1:
        raise SMSError(data.get("message") or "SMS.ir rejected the request")
    if settings.DEBUG:
        logger.warning("SMS.ir OTP accepted for %s (code=%s, response=%s)", phone, code, data)


def send_sms(phone: str, text: str) -> None:
    # shortcut: reminders stay log-only until a reminder template/line is configured
    logger.warning("SMS to %s: %s", phone, text)
