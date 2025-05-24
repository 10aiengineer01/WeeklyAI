from django.db import models


class Subscriber(models.Model):
    email = models.EmailField(unique=True)
    consent = models.BooleanField()
    created_at = models.DateTimeField(auto_now_add=True)
    confirmed = models.BooleanField(default=False)

    def __str__(self) -> str:
        return self.email
