from django.db import models
from django.urls import reverse


class Issue(models.Model):
    slug = models.SlugField(unique=True)
    title = models.CharField(max_length=200)
    teaser = models.TextField(blank=True)
    hero_image = models.ImageField(upload_to='newsletter/', blank=True, null=True)
    html_body = models.TextField()
    published_at = models.DateTimeField()

    class Meta:
        ordering = ['-published_at']

    def __str__(self) -> str:  # pragma: no cover - simple representation
        return self.title

    def get_absolute_url(self) -> str:
        return reverse('archive_detail', args=[self.slug])
