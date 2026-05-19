from django.urls import path

from .views import ProjectDashboardView, ProjectDetailView

app_name = 'projects'

urlpatterns = [
    path('dashboard/', ProjectDashboardView.as_view(), name='dashboard'),
    path('<slug:slug>/detail/', ProjectDetailView.as_view(), name='detail'),
]
