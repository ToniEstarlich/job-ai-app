from django.db import models

class Source(models.Model):
    name = models.CharField(max_length=200)
    url = models.URLField()
    last_scraped = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.name

class Job(models.Model):
    source = models.ForeignKey(Source, on_delete=models.SET_NULL, null=True, blank=True)
    title = models.CharField(max_length=400)
    company = models.CharField(max_length=200, blank=True)
    location = models.CharField(max_length=200, blank=True)
    url = models.URLField(max_length=1000)
    description = models.TextField(blank=True)
    date_posted = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    raw_json = models.JSONField(null=True, blank=True)

    def __str__(self):
        return f"{self.title} - {self.company}"
