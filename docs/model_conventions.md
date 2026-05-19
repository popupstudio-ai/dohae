# Model Creation Conventions

When creating new Django models, follow this pattern:

## Basic Model Structure

```python
from django.db import models
from django.db.models.signals import pre_save

from utils.generator_utils import unique_string_generator


class ModelName(models.Model):
    slug = models.SlugField(blank=True, null=True, unique=True)
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, default='')
    active = models.BooleanField(default=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['-timestamp']


def modelname_pre_save_receiver(sender, instance, *args, **kwargs):
    if not instance.slug:
        instance.slug = unique_string_generator(instance, new_slug=None)


pre_save.connect(modelname_pre_save_receiver, sender=ModelName)
```

## Required Fields

Every model should include these standard fields:

- `slug` — SlugField for URL-friendly unique identifier (auto-generated)
- `name` — CharField for the display name
- `active` — BooleanField for soft delete functionality
- `timestamp` — DateTimeField with `auto_now_add=True` for creation time (always use `timestamp`, never `created_at`)
- `updated` — DateTimeField with `auto_now=True` for last update time

## Slug Auto-Generation

The slug is automatically generated using a pre_save signal:

1. Import `pre_save` from `django.db.models.signals`
2. Import `unique_string_generator` from `utils.generator_utils`
3. Create a `modelname_pre_save_receiver` function that generates slug if empty
4. Connect the receiver to the model using `pre_save.connect()`

## Naming Conventions

- Model class: `PascalCase` (e.g., `Project`, `Company`)
- Pre-save receiver: `modelname_pre_save_receiver` (e.g., `project_pre_save_receiver`)
- Related name for ForeignKey: plural lowercase (e.g., `related_name='companies'`)

## ForeignKey Relationships

When adding ForeignKey relationships:

```python
project = models.ForeignKey(
    Project,
    on_delete=models.CASCADE,
    related_name='companies'
)
```

- Use `on_delete=models.CASCADE` for dependent models
- Always specify `related_name` for reverse lookups

## Meta Options

Common Meta options to include:

```python
class Meta:
    ordering = ['-timestamp']  # Newest first
    verbose_name_plural = 'Companies'  # For irregular plurals
```

## Admin Registration

**Every model must be registered in admin.py after creation.** Follow this pattern:

```python
from django.contrib import admin

from .models import ModelName


class ModelNameAdmin(admin.ModelAdmin):

    def time_dates(self, obj):
        return obj.timestamp.strftime('%Y.%m.%d')

    time_dates.admin_order_field = 'timestamp'
    time_dates.short_description = 'Created Date'

    list_display = ['__str__', 'name', 'time_dates']
    list_filter = ['active']
    search_fields = ['name']

    class Meta:
        model = ModelName


admin.site.register(ModelName, ModelNameAdmin)
```

### Admin Registration Guidelines

- Always create a custom `ModelNameAdmin` class (not just `admin.site.register(Model)`)
- Include `time_dates` method for displaying formatted timestamps
- Set appropriate `list_display` fields for quick overview
- Add `list_filter` for common filtering needs
- Include `search_fields` for searchable columns
- For ForeignKey fields in search, use double underscore: `'company__name'`
