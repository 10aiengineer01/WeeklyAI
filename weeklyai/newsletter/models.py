from django.db import models


class Subscriber(models.Model):
    email = models.EmailField(unique=True)
    confirmed = models.BooleanField(default=False)

    def __str__(self):
        return self.email
