import datetime
import random
import string
import re

from django.contrib.auth.hashers import check_password
from django.core.exceptions import ObjectDoesNotExist
from django.utils import timezone

# from rest_framework import serializers
# from rest_framework.views import exception_handler

# from .data import ErrorStatus


def random_string_generator(size=16, chars=string.ascii_lowercase + string.digits):
    return ''.join(random.choice(chars) for _ in range(size))
	# return 1000

def unique_account_name_generator(instance, size=10):
	account_name = random_string_generator(size=size)

	Klass = instance.__class__
	qs_exists = Klass.objects.filter(name=account_name).exists()
	# count =1
	# while count<10:
	# 	print(count)
	# 	count += 1
	if qs_exists:
		return unique_account_name_generator(instance, size=size)
	# print(account_name)
	# account_name = 1001
	return account_name

def unique_string_generator(instance, new_slug=None):    
    if new_slug is not None:
        slug = new_slug
    else:
        slug = random_string_generator()

    Klass = instance.__class__
    qs_exists = Klass.objects.filter(slug=slug).exists()
    if qs_exists:
        new_slug = "{randstr1}-{randstr2}".format(
                    randstr1=random_string_generator(),
                    randstr2=random_string_generator(size=8)
                )
        return unique_string_generator(instance, new_slug=new_slug)
    return slug

