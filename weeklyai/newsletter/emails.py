import logging
from django.core.mail import send_mail
from django.urls import reverse
from django.utils.translation import gettext as _

from anymail.exceptions import AnymailError
from requests.exceptions import RequestException


def send_verification_email(email: str, user_id: str, request) -> bool:
    """Send a verification email and return success status."""
    verify_url = request.build_absolute_uri(reverse("verify", args=[user_id]))
    subject = _("Bitte bestätige deine Anmeldung")
    message = _("Klicke auf den folgenden Link, um deine Anmeldung abzuschließen: {url}").format(url=verify_url)
    try:
        send_mail(subject, message, None, [email])
    except (AnymailError, RequestException, Exception):
        logging.getLogger(__name__).exception("Failed to send verification email")
        return False
    return True
