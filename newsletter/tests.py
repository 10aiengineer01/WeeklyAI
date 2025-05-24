from django.test import TestCase
from django.urls import reverse

from .models import Subscriber


class SubscribeTests(TestCase):
    def test_successful_signup(self):
        response = self.client.post(reverse("subscribe"), {
            "email": "test@example.com",
            "consent": True,
        })
        self.assertRedirects(response, reverse("landing") + "?success=1")
        self.assertEqual(Subscriber.objects.count(), 1)
        sub = Subscriber.objects.first()
        self.assertEqual(sub.email, "test@example.com")
        self.assertTrue(sub.consent)

    def test_duplicate_email_rejected(self):
        Subscriber.objects.create(email="dup@example.com", consent=True)
        response = self.client.post(reverse("subscribe"), {
            "email": "dup@example.com",
            "consent": True,
        })
        self.assertEqual(Subscriber.objects.count(), 1)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "already subscribed")

    def test_unsubscribe(self):
        Subscriber.objects.create(email="unsub@example.com", consent=True)
        response = self.client.get(
            reverse("unsubscribe", args=["unsub@example.com"])
        )
        self.assertRedirects(response, reverse("landing") + "?unsubscribed=1")
        self.assertEqual(Subscriber.objects.count(), 0)


class LegalPagesTests(TestCase):
    def test_impressum_page(self):
        response = self.client.get(reverse("impressum"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Impressum")

    def test_datenschutz_page(self):
        response = self.client.get(reverse("datenschutz"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Datenschutzerkl")
