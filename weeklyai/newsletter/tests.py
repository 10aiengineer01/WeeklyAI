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
        patcher = patch("newsletter.views.get_client", return_value=self.fake_client)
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

        with patch("newsletter.views.get_client", return_value=NoneClient()):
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
            "supabase.create_client", return_value=fake_client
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
            ok = send_verification_email("user@test.com", "00000000-0000-0000-0000-000000000042", request)
        self.assertTrue(ok)
        args, kwargs = mock_mail.call_args
        self.assertIn("/verify/00000000-0000-0000-0000-000000000042/", args[1])
        if "recipient_list" in kwargs:
            self.assertEqual(kwargs["recipient_list"], ["user@test.com"])
        else:
            self.assertEqual(args[3], ["user@test.com"])

    def test_send_verification_email_failure(self):
        request = self.factory.get("/")
        with patch("newsletter.emails.send_mail", side_effect=AnymailError()):
            ok = send_verification_email("user@test.com", "00000000-0000-0000-0000-000000000001", request)
        self.assertFalse(ok)


class ArchiveViewTests(TestCase):
    def setUp(self):
        class FakeTable:
            def __init__(self, data):
                self.data = data

            def select(self, *a, **k):
                return self

            def order(self, *a, **k):
                return self

            def execute(self):
                return type("Resp", (), {"data": self.data})()

        class FakeClient:
            def __init__(self, data):
                self.data = data

            def table(self, name):
                self.table_name = name
                return FakeTable(self.data)

        self.sample = [
            {
                "slug": "first",
                "title": "First",
                "subject": "First issue",
                "content_html": "<p>Hi</p>",
                "sent_at": "2024-01-01T00:00:00",
            },
            {
                "slug": "second",
                "title": "Second",
                "subject": "Second issue",
                "content_html": "<p>More</p>",
                "sent_at": "2024-02-01T00:00:00",
            },
        ]
        self.fake_client = FakeClient(self.sample)
        patcher1 = patch("newsletter.supabase_client.get_client", return_value=self.fake_client)
        patcher2 = patch("newsletter.newsletter_data.get_client", return_value=self.fake_client)
        self.addCleanup(patcher1.stop)
        self.addCleanup(patcher2.stop)
        patcher1.start()
        patcher2.start()

    def test_archive_index_lists_issues(self):
        response = self.client.get("/newsletter/")
        self.assertEqual(response.status_code, 200)
        for item in self.sample:
            self.assertContains(response, item["title"])

    def test_archive_detail_shows_issue(self):
        response = self.client.get("/newsletter/first/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "First")
        self.assertContains(response, "Hi")


class UnsubscribeTests(TestCase):
    def setUp(self):
        class FakeTable:
            def __init__(self, parent, name):
                self.parent = parent
                self.name = name
                self.deleted = False
                self.eq_value = None
                self.inserted = None

            def insert(self, data):
                self.inserted = data
                self.parent.insert_calls.append((self.name, data))
                return self

            def delete(self):
                self.deleted = True
                return self

            def eq(self, field, value):
                self.eq_value = (field, value)
                return self

            def execute(self):
                return type("Resp", (), {"data": []})()

        class FakeClient:
            def __init__(self):
                self.tables = {}
                self.insert_calls = []

            def table(self, name):
                tbl = FakeTable(self, name)
                self.tables[name] = tbl
                return tbl

        self.fake_client = FakeClient()
        patcher = patch("newsletter.views.get_client", return_value=self.fake_client)
        self.addCleanup(patcher.stop)
        patcher.start()

    def test_get_unsubscribe_shows_form(self):
        response = self.client.get("/unsubscribe/test@example.com/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "form")

    def test_post_unsubscribe_deletes_and_records_feedback(self):
        response = self.client.post(
            "/unsubscribe/test@example.com/",
            {"email": "test@example.com", "feedback": "too many"},
        )
        self.assertEqual(response.status_code, 200)
        user_table = self.fake_client.tables.get("NewsletterDatabaseUser")
        self.assertTrue(user_table.deleted)
        self.assertEqual(user_table.eq_value, ("email", "test@example.com"))
        fb_table = self.fake_client.tables.get("NewsletterUnsubscribeFeedback")
        self.assertEqual(fb_table.inserted["feedback"], "too many")

