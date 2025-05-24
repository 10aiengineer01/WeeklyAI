from django.test import TestCase


class LegalViewTests(TestCase):
    def test_impressum_page_renders(self):
        response = self.client.get("/impressum/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="main"')
        self.assertContains(response, 'main.focus()')

    def test_datenschutz_page_renders(self):
        response = self.client.get("/datenschutz/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="main"')
        self.assertContains(response, 'main.focus()')
