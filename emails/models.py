from random import randint

from django.db import models
from django.db.models.signals import pre_save

# Create your models here.
class AuthEmail(models.Model):
	email	 		= models.CharField(verbose_name='이메일', max_length=100, blank=True, null=True)
	auth_number		 	= models.CharField(verbose_name='인증 번호', max_length=10, blank=True, null=True)
	is_approved			= models.BooleanField(default=False)
	timestamp	 		= models.DateTimeField(auto_now_add=True)
	updated 			= models.DateTimeField(auto_now=True)

	def __str__(self) :
		return self.email


def authemail_pre_save_receiver(sender, instance, *args, **kwargs):	
	instance.auth_number = randint(100000, 1000000)
		
pre_save.connect(authemail_pre_save_receiver, sender=AuthEmail)
