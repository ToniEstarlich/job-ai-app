from django.urls import path, include
from rest_framework import routers
from .views import JobViewSet, SourceViewSet, filter_jobs

router = routers.DefaultRouter()
router.register(r'jobs', JobViewSet, basename='job')
router.register(r'sources', SourceViewSet, basename='source')

urlpatterns = [
    path('', include(router.urls)),
    path('filter-jobs/', filter_jobs, name='filter_jobs'),
]
