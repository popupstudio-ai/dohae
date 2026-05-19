from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .forms import UserAdminCreationForm, UserAdminChangeForm

User = get_user_model()


class UserAdmin(BaseUserAdmin):
    # The forms to add and change user instances
    form = UserAdminChangeForm
    add_form = UserAdminCreationForm

    # The fields to be used in displaying the User model.
    # These override the definitions on the base UserAdmin
    # that reference specific fields on auth.User.
    list_display = ('user_id', 'company_name', 'plan', 'is_active', 'admin', 'timestamp')
    list_filter = ('admin', 'staff', 'plan', 'is_active')
    fieldsets = (
        (None, {'fields': ('user_id', 'password')}),
        ('회사 정보', {'fields': ('company_name', 'plan', 'license_key')}),
        ('Permissions', {'fields': ('admin', 'staff', 'is_service_checked', 'is_data_checked',
                                     'is_personal_info_checked', 'is_location_checked',
                                     'is_push_checked', 'is_active')}),
    )
    # add_fieldsets is not a standard ModelAdmin attribute. UserAdmin
    # overrides get_fieldsets to use this attribute when creating a user.
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('user_id', 'password1', 'password2')}
        ),
    )
    search_fields = ('user_id', 'company_name', 'license_key')
    ordering = ('user_id',)
    filter_horizontal = ()


admin.site.register(User, UserAdmin)

# Remove Group Model from admin. We're not using it.
admin.site.unregister(Group)
