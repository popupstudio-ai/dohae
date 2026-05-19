# import requests
import uuid
from random import randint

from datetime import timedelta

from django.conf import settings
# from django.core.urlresolvers import reverse
from django.db import models
from django.db.models import Q
from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager

from django.core.exceptions import ValidationError
# from django.template.loader import get_template
from django.utils import timezone



DEFAULT_ACTIVATION_DAYS = getattr(settings, 'DEFAULT_ACTIVATION_DAYS', 7)

PLAN_CHOICES = (
	('free', 'Free'),
	('pro', 'Pro'),
	('enterprise', 'Enterprise'),
)


class UserManager(BaseUserManager):
	def create_user(self, user_id, password=None, is_active=True, is_service_checked=False, is_data_checked=False, is_personal_info_checked=False, is_location_checked=False,
					 is_push_checked=False, is_staff=False, is_admin=False):
		if not user_id:
			raise ValueError('Users must have an user_id')
		if not password:
			raise ValueError('Users must have a password')



		user_obj =self.model(
            user_id = user_id,
		)
		user_obj.set_password(password)
		user_obj.staff = is_staff
		user_obj.admin = is_admin
		user_obj.is_active = is_active
		user_obj.is_service_checked = is_service_checked
		user_obj.is_data_checked = is_data_checked
		user_obj.is_personal_info_checked = is_personal_info_checked
		user_obj.is_location_checked = is_location_checked
		user_obj.is_push_checked = is_push_checked
		user_obj.license_key = str(uuid.uuid4())
		user_obj.save(using=self._db)
		return user_obj
		
	def create_staffuser(self, user_id, password=None):
		user = self.create_user(
            user_id = user_id,
			password=password,
			is_staff=True
		)
		return user

	def create_superuser(self, user_id, password=None):
		user = self.create_user(
			user_id = user_id,
			password=password,
			is_staff=True,
			is_admin=True
		)
		return user	


class User(AbstractBaseUser):
	user_id					= models.CharField(max_length=125, unique=True, blank=True, null=True)
	is_active				= models.BooleanField(default=False, blank=True)
	is_service_checked		= models.BooleanField(default=False, blank=True)
	is_data_checked			= models.BooleanField(default=False, blank=True)
	is_personal_info_checked	= models.BooleanField(default=False, blank=True)
	is_location_checked		= models.BooleanField(default=False, blank=True)
	is_push_checked			= models.BooleanField(default=False, blank=True)		
	staff					= models.BooleanField(default=False)
	admin 					= models.BooleanField(default=False)
	company_name			= models.CharField(max_length=255, blank=True, default='')
	plan					= models.CharField(max_length=20, choices=PLAN_CHOICES, default='free')
	license_key				= models.CharField(max_length=255, unique=True, blank=True, null=True)
	timestamp 				= models.DateTimeField(auto_now_add=True)
	updated					= models.DateTimeField(auto_now=True)

	USERNAME_FIELD = 'user_id'

	# REQUIRED_FIELDS = ['user_id']

	objects = UserManager()

	def __str__(self) :
		return self.user_id

	def get_short_name(self):
		return self.user_id

	def has_perm(self, perm, obj=None):
		return True

	def has_module_perms(self, app_label):
		return True
	
	@property
	def is_staff(self):
		return self.staff

	@property
	def is_admin(self):
		return self.admin
