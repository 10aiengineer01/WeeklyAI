from django.shortcuts import render


def impressum(request):
    """Render the impressum page with CMS content."""
    context = {
        "page": "impressum",
        "cms_block_impressum": "<p>Impressum placeholder.</p>",
    }
    return render(request, "legal.html", context)


def datenschutz(request):
    """Render the datenschutz page with CMS content."""
    context = {
        "page": "datenschutz",
        "cms_block_datenschutz": "<p>Datenschutz placeholder.</p>",
    }
    return render(request, "legal.html", context)
