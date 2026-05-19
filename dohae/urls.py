"""
URL configuration for dohae project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
"""
from django.contrib import admin
from django.urls import path, re_path, include

from django.conf import settings
from django.conf.urls.static import static

from .views import HomeView
from accounts.views import RegisterView, LoginView, ForgotPasswordView, ForgotIdView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', HomeView.as_view(), name='home'),
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('forgot-password/', ForgotPasswordView.as_view(), name='forgot_password'),
    path('forgot-id/', ForgotIdView.as_view(), name='forgot_id'),
    path('projects/', include('projects.urls', namespace='projects')),

    re_path(r'^api/accounts/', include('accounts.api.urls', namespace='accounts')),
    re_path(r'^api/profiles/', include('profiles.api.urls', namespace='profiles')),
    re_path(r'^api/emails/', include('emails.urls', namespace='emails')),
    re_path(r'^api/projects/', include('projects.api.urls', namespace='projects_api')),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
