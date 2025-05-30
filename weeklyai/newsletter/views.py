from datetime import date
from django.core.paginator import Paginator
from django.http import Http404

from django.shortcuts import render, redirect
from django.utils.translation import gettext as _

from .supabase_client import get_client
from .emails import send_verification_email
from .newsletter_data import fetch_all_issues

from datetime import datetime, timezone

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
    """Verarbeitet das Signup-Formular und speichert die Adresse."""
    if request.method != "POST":
        return redirect("landing")

    email = request.POST.get("email", "").strip()
    if not email:
        return _status(request, "error", _("Bitte gib eine gültige E-Mail-Adresse ein."))

    client = get_client()
    existing = (
        client.table("NewsletterDatabaseUser")
        .select("id,status")
        .eq("email", email)
        .maybe_single()
        .execute()
    )
    if existing and getattr(existing, "data", None):
        return _status(request, "already", _("Diese E-Mail ist bereits registriert."))

    result = (
        client.table("NewsletterDatabaseUser")
        .insert({"email": email, "status": False})
        .execute()
    )
    if not result or not getattr(result, "data", None):
        return _status(request, "error", _("Beim Speichern ist ein Fehler aufgetreten."))

    user_id = result.data[0]["id"]
    ok = send_verification_email(email, user_id, request)
    if not ok:
        return _status(request, "error", _("Beim E-Mail-Versand ist ein Problem aufgetreten."))

    return _status(
        request,
        "confirm",
        _("Fast geschafft! Bitte bestätige deine Anmeldung."),
    )


# -----------------------------------------------------------
#  Abmelden – zeigt nur Feedback-Screen
# -----------------------------------------------------------
def unsubscribe(request, email):
    """Unsubscribe a user and collect optional feedback."""
    client = get_client()

    if request.method == "POST":
        # Read email from the submitted form in case the URL was tampered with
        address = request.POST.get("email", email).strip()
        feedback = request.POST.get("feedback", "").strip()

        if feedback:
            client.table("NewsletterUnsubscribeFeedback").insert(
                {"email": address, "feedback": feedback}
            ).execute()

        client.table("NewsletterDatabaseUser").delete().eq("email", address).execute()

        return _status(
            request,
            "unsubscribed",
            _(f"{address} wurde erfolgreich abgemeldet."),
        )

    return render(request, "unsubscribe_form.html", {"email": email})


def verify(request, user_id):
    """
    Bestätigt die Newsletter-Anmeldung über den Link in der E-Mail.

    • setzt status = True
    • schreibt verified_at = aktueller UTC-Zeitstempel
    • zeigt Erfolg- bzw. Fehlermeldung im Frontend
    """
    client = get_client()

    # ISO-8601-String (z. B. "2025-05-28T18:55:42.512029+00:00")
    timestamp = datetime.now(timezone.utc).isoformat()

    result = (
        client.table("NewsletterDatabaseUser")
        .update({"status": True, "verified_at": timestamp})
        .eq("id", str(user_id))        # str() schadet nicht, auch wenn user_id schon str ist
        .execute()
    )

    if result and getattr(result, "data", None):
        return _status(request, "confirmed", _("Deine Anmeldung wurde bestätigt."))
    return _status(request, "error", _("Der Bestätigungslink ist ungültig."))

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
            "cms_block_datenschutz": (
                "<p>(Stand: 27. Mai 2025)</p>"
                "<h2>1. Verantwortlicher</h2>"
                "<p>Die Angaben zum Verantwortlichen finden Sie im Impressum.</p>"
                "<h2>2. Zwecke und Rechtsgrundlage der Datenverarbeitung</h2>"
                "<p>Wenn Sie sich f\u00fcr unseren \u201eAI\u2011Newsletter\u201c anmelden, verarbeiten "
                "wir ausschlie\u00dflich Ihre E\u2011Mail-Adresse. Die Verarbeitung dient allein dem "
                "regelm\u00e4\u00dfigen Versand des Newsletters. Rechtsgrundlage ist Ihre Einwilligung "
                "gem. Art. 6 Abs. 1 lit. a DSGVO.</p>"
                "<h2>3. Anmeldung und Double\u2011Opt\u2011In</h2>"
                "<p>Die Anmeldung erfolgt im Double\u2011Opt\u2011In\u2011Verfahren: Nach Ihrer Registrierung "
                "erhalten Sie eine E\u2011Mail, in der Sie um Best\u00e4tigung gebeten werden. Erst mit "
                "dieser Best\u00e4tigung wird Ihre Adresse in unseren Versandverteiler aufgenommen." 
                "</p>"
                "<h2>4. Hosting\u2011 & Versandinfrastruktur</h2>"
                "<p>Wir nutzen Supabase Inc., 970 Toa Payoh North #07\u201104, Singapore 318992 "
                "(\"Supabase\") zum Hosting der Abonnenten\u00addatenbank. Das Projekt ist so "
                "konfiguriert, dass alle Daten ausschlie\u00dflich in Rechenzentren innerhalb der "
                "EU (Region eu\u2011central\u20111, Frankfurt am Main) gespeichert werden.</p>"
                "<h3>4.1 Auftragsverarbeitung (Art. 28 DSGVO)</h3>"
                "<p>Mit Supabase besteht derzeit noch kein wirksamer Vertrag zur "
                "Auftragsverarbeitung (AVV). Der Abschluss des von Supabase bereitgestellten "
                "Data Processing Agreement wird aktuell vorbereitet und erfolgt vor Beginn "
                "der dauerhaften Speicherung personenbezogener Daten bei Supabase.</p>"
                "<p>Bis zum Wirksamwerden des AVV:</p>"
                "<ul>"
                "<li>werden Newsletter\u2011Anmeldungen serverseitig zwischengespeichert,</li>"
                "<li>sp\u00e4testens nach 14 Tagen gel\u00f6scht, falls der AVV nicht zustande kommt,</li>"
                "<li>nicht automatisiert \u00fcber Supabase versendet.</li>"
                "</ul>"
                "<h3>4.2 Newsletter\u2011Versand</h3>"
                "<p>Der Versand der Newsletter\u2011E\u2011Mails erfolgt \u00fcber unsere eigenen Server (SMTP) "
                "innerhalb der EU; es findet keine Weitergabe Ihrer Daten an weitere Dienstleister "
                "statt.</p>"
                "<h2>5. Speicherdauer</h2>"
                "<p>Wir speichern Ihre E\u2011Mail\u2011Adresse bis Sie Ihre Einwilligung widerrufen oder "
                "sich vom Newsletter abmelden. Danach wird die Adresse innerhalb von 30 Tagen "
                "gel\u00f6scht bzw. anonymisiert.</p>"
                "<h2>6. Empf\u00e4nger der Daten</h2>"
                "<p>Eine Weitergabe an Dritte findet nur im Rahmen der Auftragsverarbeitung an "
                "unseren Hosting\u2011Anbieter Supabase Inc. statt. Dar\u00fcber hinaus geben wir Ihre "
                "Daten nicht weiter.</p>"
                "<h2>7. Ihre Rechte</h2>"
                "<p>Sie haben gegen\u00fcber uns folgende Rechte hinsichtlich der Sie betreffenden "
                "personenbezogenen Daten:</p>"
                "<ul>"
                "<li>Recht auf Auskunft (Art. 15 DSGVO)</li>"
                "<li>Recht auf Berichtigung (Art. 16 DSGVO)</li>"
                "<li>Recht auf L\u00f6schung (Art. 17 DSGVO)</li>"
                "<li>Recht auf Einschr\u00e4nkung der Verarbeitung (Art. 18 DSGVO)</li>"
                "<li>Recht auf Daten\u00fcbertragbarkeit (Art. 20 DSGVO)</li>"
                "<li>Recht auf Widerruf Ihrer Einwilligung (Art. 7 Abs. 3 DSGVO)</li>"
                "<li>Recht auf Widerspruch (Art. 21 DSGVO)</li>"
                "<li>Beschwerderecht bei einer Aufsichtsbeh\u00f6rde (Art. 77 DSGVO)</li>"
                "</ul>"
                "<h2>8. Widerruf der Einwilligung & Abmeldung</h2>"
                "<p>Sie k\u00f6nnen Ihre Einwilligung zum Empfang des Newsletters jederzeit widerrufen, "
                "z.\u00a0B. \u00fcber den \u201eAbmelden\u201c-Link am Ende jeder Newsletter\u2011E-Mail oder per Nachricht "
                "an die o.\u00a0g. Kontaktdaten. Die Rechtm\u00e4\u00dfigkeit der bis zum Widerruf erfolgten "
                "Verarbeitung bleibt hiervon unber\u00fchrt.</p>"
                "<h2>9. Datensicherheit</h2>"
                "<p>Unsere Website verwendet TLS\u2011Verschl\u00fcsselung (https). Au\u00dferdem ergreifen "
                "wir technische und organisatorische Ma\u00dfnahmen, um Ihre Daten gegen Verlust, "
                "Zerst\u00f6rung oder unbefugten Zugriff zu sch\u00fctzen.</p>"
                "<h2>10. Aktualit\u00e4t dieser Datenschutzerkl\u00e4rung</h2>"
                "<p>Diese Datenschutzerkl\u00e4rung ist aktuell g\u00fcltig und hat den Stand 27. Mai 2025. "
                "Durch die Weiterentwicklung unserer Website oder ge\u00e4nderte gesetzliche Vorgaben "
                "kann es notwendig werden, diese Erkl\u00e4rung anzupassen.</p>"
            ),
        },
    )


# -----------------------------------------------------------
#  Helfer: rendert UI-Block 2
# -----------------------------------------------------------
def _status(request, code, message):
    return render(request, "status_feedback.html", {"state": code, "message": message})


# -----------------------------------------------------------
#  Newsletter Archive Views
# -----------------------------------------------------------
def archive_index(request):
    """Display a paginated list of newsletter issues fetched from Supabase."""
    issues = fetch_all_issues()
    paginator = Paginator(issues, 10)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    return render(request, "newsletter/archive.html", {"issues": page_obj, "paginator": paginator})


def archive_detail(request, slug):
    """Show a single newsletter issue."""
    issues = fetch_all_issues()
    issue_map = {i.slug: i for i in issues}
    issue = issue_map.get(slug)
    if not issue:
        raise Http404()

    index = issues.index(issue)
    prev_url = issues[index - 1].get_absolute_url() if index > 0 else None
    next_url = issues[index + 1].get_absolute_url() if index < len(issues) - 1 else None

    return render(
        request,
        "newsletter/archive.html",
        {"issue": issue, "prev_issue_url": prev_url, "next_issue_url": next_url},
    )
