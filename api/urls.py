"""
URL configuration for API endpoints.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ProblemViewSet, SolutionViewSet, SolutionRoundViewSet

router = DefaultRouter()
router.register(r'problems', ProblemViewSet, basename='problem')
router.register(r'solutions', SolutionViewSet, basename='solution')
router.register(r'rounds', SolutionRoundViewSet, basename='round')

urlpatterns = [
    path('', include(router.urls)),
]
