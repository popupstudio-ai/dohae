from django.contrib import admin

# Register your models here.
from .models import Profile


class ProfileAdmin(admin.ModelAdmin):
	def time_dates(self, obj):
		return obj.timestamp.strftime('%Y.%m.%d')
	
	time_dates.admin_order_field = 'timestamp'
	time_dates.short_description = 'Register Date'  

	list_display = ['__str__','slug','phone_number','time_dates']
	
	class Meta:
		model = Profile

admin.site.register(Profile, ProfileAdmin)
