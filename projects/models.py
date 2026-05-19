from django.db import models
from django.db.models.signals import pre_save

from utils.generator_utils import unique_string_generator


class Project(models.Model):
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


def project_pre_save_receiver(sender, instance, *args, **kwargs):
    if not instance.slug:
        instance.slug = unique_string_generator(instance, new_slug=None)


pre_save.connect(project_pre_save_receiver, sender=Project)
