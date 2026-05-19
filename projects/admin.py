from django.contrib import admin

from .models import Project

class ProjectAdmin(admin.ModelAdmin):

	def time_dates(self, obj):
		return obj.timestamp.strftime('%Y.%m.%d')

	time_dates.admin_order_field = 'timestamp'
	time_dates.short_description = 'Created Date'

	list_display = ['__str__', 'name', 'description', 'time_dates']
	search_fields = ['name']

	class Meta:
		model = Project

admin.site.register(Project, ProjectAdmin)
