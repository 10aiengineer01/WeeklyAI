from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Issue


class ArchiveTests(TestCase):
    def setUp(self):
        self.issues = [
            Issue.objects.create(
                slug=f'issue-{i}',
                title=f'Title {i}',
                teaser='t',
                html_body='<p>Body</p>',
                published_at=timezone.now() - timezone.timedelta(days=i),
            )
            for i in range(7)
        ]

    def test_pagination_first_page(self):
        url = reverse('archive_index')
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        issues = resp.context['issues']
        self.assertEqual(len(issues), 5)
        self.assertEqual(issues.paginator.num_pages, 2)

    def test_pagination_second_page(self):
        url = reverse('archive_index') + '?page=2'
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        issues = resp.context['issues']
        self.assertEqual(len(issues), 2)

    def test_detail_view(self):
        issue = self.issues[0]
        url = reverse('archive_detail', args=[issue.slug])
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.context['issue'], issue)
