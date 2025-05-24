from django.shortcuts import render, redirect
from django.urls import reverse

from .forms import SubscribeForm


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
