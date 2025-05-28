from django.test import TestCase
from unittest.mock import patch
import os
import importlib


class LegalViewTests(TestCase):
    def test_impressum_page_renders(self):
        response = self.client.get("/impressum/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="main"')
        self.assertContains(response, 'main.focus()')

    def test_datenschutz_page_renders_with_policy(self):
        response = self.client.get("/datenschutz/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="main"')
        self.assertContains(response, 'main.focus()')
        self.assertContains(response, 'Stand: 27. Mai 2025')


class SubscribeTests(TestCase):
    def setUp(self):
        class FakeTable:
            def __init__(self, parent):
                self.parent = parent
                self.data = None

            def select(self, *args, **kwargs):
                return self

            def eq(self, *args, **kwargs):
                return self

            def maybe_single(self):
                return self

            def insert(self, data):
                self.parent.inserted = data
                return self

            def update(self, data):
                self.parent.updated = data
                return self

            def delete(self):
                return self

            def execute(self):
                return type("Resp", (), {"data": self.data})()

        class FakeClient:
            def __init__(self):
                self.inserted = None
                self.updated = None

            def table(self, name):
                self.table_name = name
                return FakeTable(self)

        self.fake_client = FakeClient()
        patcher = patch("newsletter.supabase_client.get_client", return_value=self.fake_client)
        self.addCleanup(patcher.stop)
        patcher.start()

        email_patcher = patch("newsletter.views.send_verification_email", return_value=True)
        self.addCleanup(email_patcher.stop)
        email_patcher.start()

    def test_subscribe_inserts_email(self):
        response = self.client.post("/subscribe/", {"email": "test@example.com"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.fake_client.table_name, "NewsletterDatabaseUser")
        self.assertEqual(self.fake_client.inserted["email"], "test@example.com")

    def test_subscribe_handles_none_response(self):
        class NoneClient:
            def __init__(self):
                self.inserted = None

            def table(self, name):
                if not hasattr(self, "called"):
                    self.called = True

                    class SelTable:
                        def select(self_inner, *a, **k):
                            return self_inner

                        def eq(self_inner, *a, **k):
                            return self_inner

                        def maybe_single(self_inner):
                            return self_inner

                        def execute(self_inner):
                            return None

                    return SelTable()

                class InsTable:
                    def __init__(self_inner):
                        self_inner.data = [{"id": 1}]

                    def insert(self_inner, data):
                        self.inserted = data
                        return self_inner

                    def execute(self_inner):
                        return type("Resp", (), {"data": self_inner.data})()

                return InsTable()

        with patch("newsletter.supabase_client.get_client", return_value=NoneClient()):
            response = self.client.post("/subscribe/", {"email": "none@test.com"})
            self.assertEqual(response.status_code, 200)
            self.assertIsNotNone(response.context["state"])


class SupabaseClientTests(TestCase):
    def test_service_key_is_preferred(self):
        env = {
            "SUPABASE_URL": "http://example.com",
            "SUPABASE_SERVICE_KEY": "service",
            "SUPABASE_KEY": "anon",
        }
        fake_client = object()
        with patch.dict(os.environ, env, clear=True), patch(
            "newsletter.supabase_client.create_client", return_value=fake_client
        ) as mock_create:
            import newsletter.supabase_client as sc
            importlib.reload(sc)
            sc.get_client.cache_clear()

            client = sc.get_client()

            self.assertIs(client, fake_client)
            mock_create.assert_called_with("http://example.com", "service")

from django.test import RequestFactory
from anymail.exceptions import AnymailError
from requests.exceptions import RequestException
from .emails import send_verification_email


class EmailTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()

    def test_send_verification_email_success(self):
        request = self.factory.get("/")
        with patch("newsletter.emails.send_mail", return_value=1) as mock_mail:
            ok = send_verification_email("user@test.com", "42", request)
        self.assertTrue(ok)
        args, kwargs = mock_mail.call_args
        self.assertIn("/verify/42/", args[1])
        self.assertEqual(kwargs["recipient_list"], ["user@test.com"] if "recipient_list" in kwargs else args[3])

    def test_send_verification_email_failure(self):
        request = self.factory.get("/")
        with patch("newsletter.emails.send_mail", side_effect=AnymailError()):
            ok = send_verification_email("user@test.com", "1", request)
        self.assertFalse(ok)

