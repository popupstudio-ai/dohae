from django.contrib import admin

# Register your models here.
from .models import AuthSms


class AuthSmsAdmin(admin.ModelAdmin):
	list_display = ['__str__','phone_number', 'auth_number', 'is_approved']
	
	class Meta:
		model = AuthSms

admin.site.register(AuthSms, AuthSmsAdmin)
		
