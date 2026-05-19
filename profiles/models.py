import datetime
import os
import uuid
from PIL import Image

from django.conf import settings
from django.db import models
from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver

from utils.generator_utils import unique_string_generator
# from .models import Profile

User = settings.AUTH_USER_MODEL


def create_profile_img_filename(instance, filename):    
    ext = filename.split('.')[-1]
    today = datetime.date.today().strftime("%Y%m%d")
    filename = '%s.%s' % (uuid.uuid4().hex, ext)
    name = instance.name
    return os.path.join('profiles/'+ name, today , filename)


class Profile(models.Model):
    user 				= models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    following_profiles	= models.ManyToManyField("self", symmetrical=False, blank=True, related_name='followed_by_profiles')
    slug 				= models.SlugField(blank=True, null=True, unique=True)
    name		        = models.CharField(max_length=120, blank=True, default='')
    intro		        = models.TextField(blank=True, default='')  
    img 	  	        = models.ImageField(upload_to=create_profile_img_filename, blank=True, null=True)
    phone_number        = models.CharField(max_length=120, blank=True, default='')
    active				= models.BooleanField(default=True)
    timestamp			= models.DateTimeField(auto_now_add=True)
    updated				= models.DateTimeField(auto_now=True)

    def  __str__(self):
        return self.user.user_id

    @staticmethod
    def class_name():
        return 'profile'


def profile_pre_save_receiver(sender, instance, *args, **kwargs):
	if not instance.slug:
		instance.slug = unique_string_generator(instance, new_slug=None)

pre_save.connect(profile_pre_save_receiver, sender=Profile)
