from django.shortcuts import render, redirect
from django.utils.translation import gettext as _

# -----------------------------------------------------------
#  UI-Block 1  – Landing & Sign-up
# -----------------------------------------------------------
def landing(request):
    """Rendert die Landing-/Signup-Seite (kein DB-Zugriff)."""
    return render(request, "landing_signup.html")


# -----------------------------------------------------------
#  Formular abschicken → Status "confirm"
# -----------------------------------------------------------
def subscribe(request):
    """
    Minimal-Stub:
    – Nimmt E-Mail nur aus POST entgegen
    – Speichert noch nichts, schickt keine Mail
    – Zeigt sofort Status-Seite 'confirm'
    """
    if request.method != "POST":
        return redirect("landing")        # redirect ist flexibler als HttpResponseRedirect :contentReference[oaicite:3]{index=3}

    email = request.POST.get("email", "").strip()
    if not email:
        return _status(request, "error", _("Bitte gib eine gültige E-Mail-Adresse ein."))

    # später: an Supabase / DB schicken
    return _status(
        request,
        "confirm",
        _("Fast geschafft! Bitte bestätige deine Anmeldung (E-Mail-Versand folgt später)."),
    )


# -----------------------------------------------------------
#  Abmelden – zeigt nur Feedback-Screen
# -----------------------------------------------------------
def unsubscribe(request, email):
    return _status(
        request,
        "unsubscribed",
        _(f"{email} wurde erfolgreich abgemeldet – Demo-Modus, nix gelöscht."),
    )


# -----------------------------------------------------------
#  Impressum & Datenschutz  (UI-Block 4)
# -----------------------------------------------------------
def impressum(request):
    return render(
        request,
        "legal.html",
        {
            "page": "impressum",
            "cms_block_impressum": (
                "<p>Angaben gemäß § 5 TMG</p>"
                "<p>Ben Tuchtfeld</p>"
                "<h2>Kontakt</h2>"
                "<p>"
                "Telefon: +49 151 20450734<br>"
                "E-Mail: <a href=\"mailto:ben_work@outlook.de\">"
                "ben_work@outlook.de</a>"
                "</p>"
            ),
        },
    )


def datenschutz(request):
    return render(
        request,
        "legal.html",
        {
            "page": "datenschutz",
            "cms_block_datenschutz": "<p>Datenschutz – Demo-Text.</p>",
        },
    )


# -----------------------------------------------------------
#  Helfer: rendert UI-Block 2
# -----------------------------------------------------------
def _status(request, code, message):
    return render(request, "status_feedback.html", {"state": code, "message": message})
