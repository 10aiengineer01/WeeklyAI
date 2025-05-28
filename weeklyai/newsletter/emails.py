import logging
from django.core.mail import send_mail
from django.urls import reverse
from django.utils.translation import gettext as _

from anymail.exceptions import AnymailError
from requests.exceptions import RequestException


def send_verification_email(email: str, user_id: str, request) -> bool:
    verify_url = request.build_absolute_uri(
        reverse("verify", args=[user_id])
    )

    subject = _("Bitte bestätige deine Anmeldung")
    message = _(
        "Klicke auf den folgenden Link, um deine Anmeldung abzuschließen: {url}"
    ).format(url=verify_url)

    try:
        sent = send_mail(subject, message, None, [email])
        # send_mail gibt die Anzahl erfolgreich übermittelter Nachrichten zurück
        return sent == 1
    except (AnymailError, RequestException, Exception):
        logging.getLogger(__name__).exception("Failed to send verification email")
        return False
