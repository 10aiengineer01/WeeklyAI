from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, render

from .models import Issue


PER_PAGE = 5


def archive_index(request):
    issues_qs = Issue.objects.all()
    paginator = Paginator(issues_qs, PER_PAGE)
    page_number = request.GET.get('page')
    issues = paginator.get_page(page_number)

    if request.GET.get('partial'):
        return render(
            request, 'newsletter/archive.html', {'issues': issues, 'paginator': paginator}
        )
    return render(
        request,
        'newsletter/archive.html',
        {
            'issues': issues,
            'paginator': paginator,
        },
    )


def archive_detail(request, slug):
    issue = get_object_or_404(Issue, slug=slug)
    next_issue = (
        Issue.objects.filter(published_at__lt=issue.published_at)
        .order_by('-published_at')
        .first()
    )
    prev_issue = (
        Issue.objects.filter(published_at__gt=issue.published_at)
        .order_by('published_at')
        .first()
    )
    context = {
        'issue': issue,
        'next_issue_url': next_issue.get_absolute_url() if next_issue else None,
        'prev_issue_url': prev_issue.get_absolute_url() if prev_issue else None,
    }
    return render(request, 'newsletter/archive.html', context)
