from django.shortcuts import redirect, render
from django.utils.translation import gettext as _

from .models import Subscriber


def landing(request):
    return render(request, "landing.html")


def subscribe(request):
    """Simple subscription view accepting POST with 'email'."""
    email = request.POST.get("email")
    if not email:
        return redirect("status", code="error")

    subscriber, created = Subscriber.objects.get_or_create(email=email)
    if created:
        return redirect("status", code="confirm")
    else:
        return redirect("status", code="already")


def unsubscribe(request, email):
    try:
        Subscriber.objects.get(email=email).delete()
        return redirect("status", code="unsubscribed")
    except Subscriber.DoesNotExist:
        return redirect("status", code="error")


def status(request, code):
    messages = {
        "confirm": _("Fast geschafft! Bitte bestätige deine Anmeldung."),
        "confirmed": _("Willkommen bei WeeklyAI! Du bist jetzt angemeldet."),
        "unsubscribed": _("Du hast dich erfolgreich abgemeldet."),
        "already": _("Du warst bereits angemeldet – schau in dein Postfach."),
        "error": _("Ups, da ist etwas schiefgelaufen. Versuche es später erneut."),
    }
    return render(
        request,
        "status_feedback.html",
        {"state": code, "message": messages.get(code)},
    )
