from django.contrib import admin
from .models import Job, Source

@admin.register(Source)
class SourceAdmin(admin.ModelAdmin):
    list_display = ('name', 'url', 'last_scraped')

@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ('title', 'company', 'location', 'source', 'date_posted', 'created_at')
    list_filter = ('source', 'date_posted')
    search_fields = ('title', 'company', 'description')
