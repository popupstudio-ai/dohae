from django.contrib import admin
from .models import AuthEmail


class AuthEmailAdmin(admin.ModelAdmin):
	list_display = ['__str__','email','auth_number','is_approved']

	class Meta:
		model = AuthEmail

admin.site.register(AuthEmail, AuthEmailAdmin)
