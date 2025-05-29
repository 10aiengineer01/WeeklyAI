from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional

from .supabase_client import get_client

@dataclass
class Issue:
    slug: str
    title: str
    teaser: str
    html_body: str
    published_at: Optional[datetime]
    hero_image: Optional[str] = None

    def get_absolute_url(self) -> str:
        from django.urls import reverse
        return reverse("archive_detail", args=[self.slug])

def _parse_datetime(value: str) -> Optional[datetime]:
    try:
        return datetime.fromisoformat(value)
    except Exception:
        return None

def fetch_all_issues() -> List[Issue]:
    client = get_client()
    result = (
        client.table("NewsletterDatabaseText")
        .select("slug,title,subject,content_html,sent_at")
        .order("sent_at", desc=True)
        .execute()
    )
    rows = result.data if result and getattr(result, "data", None) else []
    issues: List[Issue] = []
    for row in rows:
        issues.append(
            Issue(
                slug=row.get('slug'),
                title=row.get('title') or row.get('subject') or '',
                teaser=row.get('subject') or '',
                html_body=row.get('content_html') or '',
                published_at=_parse_datetime(row.get('sent_at')),
            )
        )
    return issues
