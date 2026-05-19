from django.conf import settings
from django.views.generic.base import TemplateView


class RegisterView(TemplateView):
    template_name = "accounts/register.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['google_client_id'] = settings.GOOGLE_OAUTH_CLIENT_ID
        return context


class LoginView(TemplateView):
    template_name = "accounts/login.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['google_client_id'] = settings.GOOGLE_OAUTH_CLIENT_ID
        return context


class ForgotPasswordView(TemplateView):
    template_name = "accounts/forgot_password.html"


class ForgotIdView(TemplateView):
    template_name = "accounts/forgot_id.html"
