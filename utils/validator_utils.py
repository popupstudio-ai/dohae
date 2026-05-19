import datetime
import random
import string
import re

from django.contrib.auth.hashers import check_password
from django.core.exceptions import ObjectDoesNotExist, MultipleObjectsReturned
from django.utils import timezone

from rest_framework import serializers
# from rest_framework.views import exception_handler

from .error_data import ErrorStatus
from .custom_exceptions import ValidationError
# from rest_framework.exceptions import ValidationError

	
def obj_duplicate_validator(data, model_name, lookup_fields=None, optional_boolean_fields_dict=None):
	print('obj dulpicate validator called...')
	# field_value = data[field_name]
	print(data)
	if lookup_fields is not None:
		query_dict = {}
		try: 
			for i in list(data.items()):
				if i[0] in lookup_fields:
					query_dict[i[0]] = i[1]
			print(query_dict)
			if optional_boolean_fields_dict is not None:
				try:
					obj = model_name.objects.get(**query_dict, **optional_boolean_fields_dict)
					if obj:
						status_obj = ErrorStatus['already_exist']
						query_dict_keys = "_".join(str(x) for x in list(query_dict.keys()))
						optional_boolean_fields_dict_keys = "_".join(str(x) for x in list(optional_boolean_fields_dict.keys()))
						err_dict = {"code":status_obj.code, "message":f'{query_dict_keys}_{optional_boolean_fields_dict_keys}_{status_obj.err_name}'}
						raise ValidationError(err_dict)
				except ObjectDoesNotExist:
					pass

			print(query_dict)
			obj = model_name.objects.get(**query_dict)	

			if obj:
				status_obj = ErrorStatus['already_exist']
				# print(status_obj)
				query_dict_keys = "_".join(str(x) for x in list(query_dict.keys()))		
				err_dict = {"code":status_obj.code, "message":f'{query_dict_keys}_{status_obj.err_name}'}
				raise ValidationError(err_dict) 
		except ObjectDoesNotExist:
			pass


def empty_value_validator(data, lookup_fields=None):
	# print(data)
	# print(data.items())
	# print(type(data.items()))
	if lookup_fields is not None:
		query_dict = {}
		for i in list(data.items()):
			if i[0] in lookup_fields:
				query_dict[i[0]] = i[1]
		
		# print(query_dict)
		for i in list(query_dict.items()):
			if i[1] == "" or i[1] == None :
				status_obj = ErrorStatus['empty_value']
				# print(status_obj)	
				err_dict = {"code":status_obj.code, "message":f'{i[0]}_{status_obj.err_name}'}
				raise ValidationError(err_dict)
	else:
		for i in list(data.items()):
			if i[1] == "" or i[1] == None :
				status_obj = ErrorStatus['empty_value']
				# # print(status_obj)	
				err_dict = {"code":status_obj.code, "message":f'{i[0]}_{status_obj.err_name}'}
				raise ValidationError(err_dict)


# @time_limit_dec
#lookup fields must be provided not None or the func will be failed
def obj_not_exist_validator(data, model_name, lookup_fields=None, optional_boolean_fields_dict=None):
	# print('obj not exist validator called...')
	# print(lookup_fields)
	if lookup_fields is not None:
		query_dict = {}
		try: 
			for i in list(data.items()):
				print("i: ",i)
				print('lookup fields: ',lookup_fields)
				if i[0] in lookup_fields:
					query_dict[i[0]] = i[1]
			# print(query_dict)

			#dict = {is_approved:True}
			if optional_boolean_fields_dict is not None:
				try:
					obj = model_name.objects.get(**query_dict, **optional_boolean_fields_dict)
					return obj
				except ObjectDoesNotExist:
					status_obj = ErrorStatus['not_exist']
					query_dict_keys = "_".join(str(x) for x in list(query_dict.keys()))
					optional_boolean_fields_dict_keys = "_".join(str(x) for x in list(optional_boolean_fields_dict.keys()))
					# print(query_dict_keys, optional_boolean_fields_dict_keys)
					err_dict = {"code":status_obj.code, "message":f'{query_dict_keys}_{optional_boolean_fields_dict_keys}_{status_obj.err_name}'}
					raise ValidationError(err_dict)

			obj = model_name.objects.get(**query_dict)
			pass
		except ObjectDoesNotExist:
			status_obj = ErrorStatus['not_exist']
			# print(status_obj)
			query_dict_keys = "_".join(str(x) for x in list(query_dict.keys()))		
			err_dict = {"code":status_obj.code, "message":f'{query_dict_keys}_{status_obj.err_name}'}
			raise ValidationError(err_dict) 


def time_limit_validator(data, model_name, lookup_fields=None, minutes=3):
	# print('time limit validator called...')
	# print(data)
	# print(list(data.keys())[0])
	# field_value = data[field_name]
	# field_value2 = data[field_name2]
	# query_dict = {field_name:field_value, field_name2:field_value2}
	if lookup_fields is not None:
		query_dict = {}
		try: 
			for i in list(data.items()):
				if i[0] in lookup_fields:
					query_dict[i[0]] = i[1]
			print(query_dict)
			time_limit = timezone.now() - datetime.timedelta(minutes=minutes)
			
			obj = model_name.objects.get(**query_dict, updated__gte=time_limit)
			print(obj)
			pass
		except ObjectDoesNotExist:
			status_obj = ErrorStatus['time_limit_exceed']
			# print(status_obj)
			query_dict_keys = "_".join(str(x) for x in list(query_dict.keys()))			
			err_dict = {"code":status_obj.code, "message":f'{minutes} minutes_{query_dict_keys}_{status_obj.err_name}'}
			raise ValidationError(err_dict) 


def min_length_validator(data, min_length=8, lookup_fields=None):
	if lookup_fields is not None:
		for i in list(data.items()):
			if i[0] in lookup_fields:
				if len(i[1]) < min_length:
					status_obj = ErrorStatus['min_length_not_met']
					err_dict = {"code":status_obj.code, "message":f'{i[0]}_{min_length}_{status_obj.err_name}'}
					raise ValidationError(err_dict) 
	
	else:
		for i in list(data.items()):
			if len(i[1]) < min_length:
				status_obj = ErrorStatus['min_length_not_met']
				err_dict = {"code":status_obj.code, "message":f'{i[0]}_{min_length}_{status_obj.err_name}'}
				raise ValidationError(err_dict) 

def pair_match_validator(data, lookup_fields=None):
	if lookup_fields is not None:
		value1 = data[lookup_fields[0]]
		value2 = data[lookup_fields[1]]
		if value1 == value2:
			pass
		else:
			status_obj = ErrorStatus['pair_not_match']
			err_dict = {"code":status_obj.code,"message":f'{lookup_fields[0]}_{lookup_fields[1]}_{status_obj.err_name}'}
			raise ValidationError(err_dict)

def terms_check_validator(data, lookup_fields=None, mandatory_fields=None):
	if lookup_fields is not None:
		for i in list(data.items()):
			if i[0] in lookup_fields:
				if i[0] in mandatory_fields and i[1] == False :
					status_obj = ErrorStatus['check_needed']
					err_dict = {"code":status_obj.code, "message":f'{i[0]}_{status_obj.err_name}'}
					raise ValidationError(err_dict) 
				else:
					pass
	else:
		for i in list(data.items()):
			if i[0] in mandatory_fields and i[1] == False:
				status_obj = ErrorStatus['check_needed']
				err_dict = {"code":status_obj.code, "message":f'{i[0]}_{status_obj.err_name}'}
				raise ValidationError(err_dict) 
			else:
				pass

def password_condition_validator(data, lookup_fields=None):
	# print('pw validator called')
	# condition = re.compile('^(?=.*[a-z])(?=.*\d)(?=.*[@$!%*#?&\^])')
	# 최소 한개의 영문자 + 최소 한개의 숫자 + 최소 한개의 특수 문자 + 최소 8자
	condition = re.compile('^(?=.*[A-Za-z])(?=.*\d)(?=.*[@$!%*#?&])[A-Za-z\d@$!%*#?&]{8,}$')
	if lookup_fields is not None:
		for i in list(data.items()):
			if i[0] in lookup_fields:				
				m = condition.match(i[1])
				# print(m)	
				if m is None:
					status_obj = ErrorStatus['condition_not_met']
					err_dict = {"code":status_obj.code, "message":f'{i[0]}_{status_obj.err_name}'}
					raise ValidationError(err_dict)
				else: 
					pass
	else:
		for i in list(data.items()):
			m = condition.match(i[1])
			# print(m)	
			if m is None:
				status_obj = ErrorStatus['condition_not_met']
				err_dict = {"code":status_obj.code, "message":f'{i[0]}_{status_obj.err_name}'}
				raise ValidationError(err_dict)
			else: 
				pass

def password_check_validator(data, model_name, user_id_field_name, pw_field_name):
	# if lookup_fields is not None:
	user_id = data[user_id_field_name]
	password = data[pw_field_name]
	kwargs = {user_id_field_name:user_id}
	# print(kwargs)
	user_obj = model_name.objects.get(**kwargs)
	# print(user_obj)
	if check_password(password, user_obj.password):
		# print('check password block')
		pass
	else:
		# print('else block')
		status_obj = ErrorStatus['wrong_password']
		err_dict = {"code":status_obj.code,"message":status_obj.err_name}
		raise ValidationError(err_dict)
	return data	


def value_not_be_empty_validator(data, lookup_fields=None):
	# print(data)
	# print(data.items())
	# print(type(data.items()))
	if lookup_fields is not None:
		query_dict = {}
		for i in list(data.items()):
			if i[0] in lookup_fields:
				query_dict[i[0]] = i[1]
		
		# print(query_dict)
		for i in list(query_dict.items()):
			if i[1] != "" or i[1] != None :
				status_obj = ErrorStatus['value_must_be_empty']
				# print(status_obj)	
				err_dict = {"code":status_obj.code, "message":f'{i[0]}_{status_obj.err_name}'}
				raise ValidationError(err_dict)
	else:
		for i in list(data.items()):
			if i[1] != "" or i[1] != None :
				status_obj = ErrorStatus['value_must_be_empty']
				# # print(status_obj)	
				err_dict = {"code":status_obj.code, "message":f'{i[0]}_{status_obj.err_name}'}
				raise ValidationError(err_dict)

def email_auth_info_validator(model, email, auth_number):
	try: 
		obj = model.objects.get(email=email)	
		if obj.auth_number != auth_number:
			status_obj = ErrorStatus['not_exist']
			# print(status_obj)
			err_dict = {"code":status_obj.code, "message":f'auth_number_{status_obj.err_name}'}
			raise ValidationError(err_dict)			
		elif obj.is_approved == False :
			status_obj = ErrorStatus['not_exist']
			# print(status_obj)
			err_dict = {"code":status_obj.code, "message":f'email_is_approved_{status_obj.err_name}'}
			raise ValidationError(err_dict)
		
	except ObjectDoesNotExist:
		status_obj = ErrorStatus['not_exist']
		# print(status_obj)
		err_dict = {"code":status_obj.code, "message":f'auth_email_{status_obj.err_name}'}
		raise ValidationError(err_dict) 