from random import randint

from django.db import models
from django.db.models.signals import pre_save

# Create your models here.
class AuthSms(models.Model):
	phone_number 		= models.CharField(verbose_name='휴대폰 번호', max_length=30, blank=True, null=True)
	auth_number		 	= models.CharField(verbose_name='인증 번호', max_length=10, blank=True, null=True)
	is_approved			= models.BooleanField(default=False)
	timestamp	 		= models.DateTimeField(auto_now_add=True)
	updated 			= models.DateTimeField(auto_now=True)

	def __str__(self) :
		return self.phone_number



def authsms_pre_save_receiver(sender, instance, *args, **kwargs):	
	instance.auth_number = randint(1000, 10000)
		
pre_save.connect(authsms_pre_save_receiver, sender=AuthSms)
