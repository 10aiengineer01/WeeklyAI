from django import forms

from .models import Subscriber


class SubscribeForm(forms.ModelForm):
    class Meta:
        model = Subscriber
        fields = ["email", "consent"]

    def clean_email(self):
        email = self.cleaned_data.get("email")
        if Subscriber.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("This email is already subscribed.")
        return email
