from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse

from .forms import SubscribeForm
from .models import Subscriber


def landing(request):
    form = SubscribeForm()
    return render(request, "newsletter/landing_signup.html", {"form": form})


def subscribe(request):
    if request.method == "POST":
        form = SubscribeForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect(reverse("landing") + "?success=1")
    else:
        form = SubscribeForm()
    return render(request, "newsletter/landing_signup.html", {"form": form})


def unsubscribe(request, email):
    """Remove a subscriber by email and redirect to landing."""
    subscriber = get_object_or_404(Subscriber, email=email)
    subscriber.delete()
    return redirect(reverse("landing") + "?unsubscribed=1")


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
