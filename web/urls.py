"""
URL configuration for web interface.
"""
from django.urls import path
from . import views

app_name = 'web'

urlpatterns = [
    path('', views.index, name='index'),
    path('problems/', views.ProblemListView.as_view(), name='problem_list'),
    path('problems/new/', views.ProblemCreateView.as_view(), name='problem_create'),
    path('problems/<uuid:pk>/', views.ProblemDetailView.as_view(), name='problem_detail'),
    path('problems/<uuid:pk>/retry/', views.problem_retry, name='problem_retry'),
    path('problems/<uuid:pk>/delete/', views.problem_delete, name='problem_delete'),
]
