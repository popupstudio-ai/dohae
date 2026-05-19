# Admin Registration Conventions

When registering models in Django admin, follow this pattern:

```python
from django.contrib import admin
from .models import ModelName

class ModelNameAdmin(admin.ModelAdmin):

    def time_dates(self, obj):
        return obj.timestamp.strftime('%Y.%m.%d')

    time_dates.admin_order_field = 'timestamp'
    time_dates.short_description = 'Created Date'

    list_display = ['__str__', 'name', 'description', 'time_dates']
    search_fields = ['name']

    class Meta:
        model = ModelName

admin.site.register(ModelName, ModelNameAdmin)
```

## Key Conventions

- Create a `ModelNameAdmin` class extending `admin.ModelAdmin`
- Add `time_dates` method to format timestamp as `YYYY.MM.DD`
- Set `admin_order_field` and `short_description` on the method
- Include `list_display` with `__str__`, key fields, and `time_dates`
- Include `search_fields` with searchable text fields
- Add `Meta` class with the model reference
- Pass both model and admin class to `admin.site.register()`
