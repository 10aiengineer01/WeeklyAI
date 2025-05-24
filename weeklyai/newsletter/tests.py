from django.test import TestCase
from django.urls import reverse

from .models import Subscriber


class StatusViewTests(TestCase):
    messages = {
        "confirm": "Fast geschafft! Bitte bestätige deine Anmeldung.",
        "confirmed": "Willkommen bei WeeklyAI! Du bist jetzt angemeldet.",
        "unsubscribed": "Du hast dich erfolgreich abgemeldet.",
        "already": "Du warst bereits angemeldet – schau in dein Postfach.",
        "error": "Ups, da ist etwas schiefgelaufen. Versuche es später erneut.",
    }

    def test_status_messages(self):
        for code, msg in self.messages.items():
            response = self.client.get(reverse("status", args=[code]))
            self.assertContains(response, msg)


class SubscribeFlowTests(TestCase):
    def test_subscribe_creates_and_redirects(self):
        response = self.client.post(reverse("subscribe"), {"email": "a@b.com"})
        self.assertRedirects(response, reverse("status", args=["confirm"]))
        self.assertTrue(Subscriber.objects.filter(email="a@b.com").exists())

    def test_subscribe_existing_redirects_already(self):
        Subscriber.objects.create(email="a@b.com")
        response = self.client.post(reverse("subscribe"), {"email": "a@b.com"})
        self.assertRedirects(response, reverse("status", args=["already"]))

    def test_unsubscribe_redirects(self):
        Subscriber.objects.create(email="x@y.com")
        response = self.client.get(reverse("unsubscribe", args=["x@y.com"]))
        self.assertRedirects(response, reverse("status", args=["unsubscribed"]))
        self.assertFalse(Subscriber.objects.filter(email="x@y.com").exists())

