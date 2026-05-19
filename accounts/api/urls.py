from django.urls import path, re_path, include

from .views import (AuthCreateAPIView,
					EmailAuthCreateAPIView,
					UserCreateAPIView,
					UserUpdateAPIView,
					UserDeleteAPIView,
					ExpertUserCreateAPIView,
					InvestorUserCreateAPIView,
					PasswordResetAPIView,
					LoginAPIView,
					LogoutAPIView,
					# TermsOfServiceAPIView,
					IdValidateAPIView,
					RegisterAPIView,
					GoogleLoginAPIView,
					)

app_name = 'accounts'
urlpatterns = [
    re_path(r'^auth/$', AuthCreateAPIView.as_view(), name='auth_create'),
	re_path(r'^email-auth/$', EmailAuthCreateAPIView.as_view(), name='email_auth_create'),
	re_path(r'^create/$', UserCreateAPIView.as_view(), name='user_create'),
	re_path(r'^update/$', UserUpdateAPIView.as_view(), name='user_update'),
	re_path(r'^delete/$', UserDeleteAPIView.as_view(), name='user_delete'),
	re_path(r'^expert/create/$', ExpertUserCreateAPIView.as_view(), name='expert_user_create'),
	re_path(r'^investor/create/$', InvestorUserCreateAPIView.as_view(), name='investor_user_create'),
	re_path(r'^login/$', LoginAPIView.as_view(), name='login'),
	re_path(r'^logout/$', LogoutAPIView.as_view(), name='logout'),
	# re_path(r'^terms-of-service/$', TermsOfServiceAPIView.as_view(), name='login'),
	re_path(r'^password-reset/$', PasswordResetAPIView.as_view(), name='password_reset_update'),
	re_path(r'^id-validate/$', IdValidateAPIView.as_view(), name='id_validate'),
	re_path(r'^register/$', RegisterAPIView.as_view(), name='register'),
	re_path(r'^google-login/$', GoogleLoginAPIView.as_view(), name='google_login'),
]

