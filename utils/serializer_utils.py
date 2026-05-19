from django.core.exceptions import FieldError
from django.core.exceptions import ObjectDoesNotExist

from .custom_exceptions import ValidationError
from .error_data import ErrorStatus
from .permission_utils import (raise_permission_denied_error, raise_not_found_error)

from profiles.models import Profile
# from startups.models import Startup


def update_validated_data_remove_invalid_field(validated_data,invalid_field):
	del validated_data[invalid_field]
	return validated_data	


def update_validated_data_related_obj(related_obj_model, related_obj_field_name, validated_data):
	_dict = {}
	try:
		print('---------------related_obj_field_name: ',related_obj_field_name,"-------------------")
		print("validated_data[related_obj_field_name]",validated_data[related_obj_field_name])
		print(type(validated_data[related_obj_field_name]))
		#_dict[related_obj_field_name] = related_obj_model.objects.get(slug=validated_data[related_obj_field_name])

		if not isinstance(validated_data[related_obj_field_name], str):
			# list,tuple 등 일때
			_dict[related_obj_field_name] = list(related_obj_model.objects.filter(slug__in=validated_data[related_obj_field_name]))
		else:
			_dict[related_obj_field_name] = related_obj_model.objects.get(slug=validated_data[related_obj_field_name])
		
		validated_data.update(_dict)
		return validated_data	
	except ObjectDoesNotExist:
		# print('error called')
		raise_not_found_error(related_obj_field_name)
	

def update_kwarg(obj_lookup_field_name, validated_data):
	_dict = {}
	_dict[obj_lookup_field_name] = validated_data[obj_lookup_field_name]
	# print(_dict)
	return _dict

def get_profile_obj(retrieve_type, *arg, obj_field_name=None, related_obj_field_name=None, second_related_obj_field_name=None, validated_data=None):
	#main obj == profile
	#obj field name 만 입력
	if retrieve_type == 1:
		try: 
			# obj_instance = obj_model.objects.get(slug=validated_data['slug'])
			# obj_profile = obj_instance
			_kwarg = {'slug' : validated_data['slug']}
			obj_profile = Profile.objects.filter(**_kwarg)[0]
			#obj_profile = Startup.objects.filter(**_kwarg)[0]
			# print(obj_profile)
			print('get profile obj 1 called ...')
			return obj_profile
		except ObjectDoesNotExist:
			print('get profile obj 1 error obj does not exist error')
			raise_not_found_error()
		except IndexError:
			print('get profile obj 1 error index error')
			raise_not_found_error()
	#main obj == cartoon
	#cartoon.profile == owner
	#obj field name 만 입력 
	elif retrieve_type == 2:
		try:
			print('get profile obj 2 call ...')

			# obj_instance = obj.objects.get(slug=validated_data['slug'])
			# obj_profile = obj_instance.profile
			_kwarg = {f'{obj_field_name}__slug' : validated_data['slug']}
			obj_profile = Profile.objects.filter(**_kwarg)[0]
			# print(obj_profile)
			print('get profile obj 2 called ...')
			# print(obj_profile)		
			return obj_profile
		except ObjectDoesNotExist:
			print('get profile obj 2 error')			
			raise_not_found_error()
		except IndexError:
			print('get profile obj 2 error')
			raise_not_found_error()

	#related obj == cartoon
	#episode.cartoon.profile == owner 
	#related field name 과 obj field name 입력
	elif retrieve_type == 3:
		try:
			# validated_data[related_obj_field_name] = related obj instance 로 변화되었음 
			# updated validated data 과정에서			
			# related_obj_instance = related_obj.objects.get(slug=validated_data[related_obj_field_name].slug)
			# obj_instance = obj.objects.get(slug=validated_data['slug'])
			print('get profile obj',{related_obj_field_name},{obj_field_name},validated_data['slug'])

			_kwarg = {f'{related_obj_field_name}__{obj_field_name}__slug' : validated_data['slug']}
			obj_profile = Profile.objects.filter(**_kwarg)[0]
			# print(obj_profile)
			# _kwarg = {f'{obj_field_name}__slug':validated_data['slug']}
			# print(_kwarg)
			# r_obj = related_obj.objects.filter(**_kwarg)
			# print(r_obj)
			# related_obj_profile = validated_data[related_obj_field_name].profile			
			print('get profile obj 3 called ...')
			return obj_profile		
		except ObjectDoesNotExist:
			print('get profile obj 3 error')
			raise_not_found_error()
		except IndexError:
			print('get profile obj 3 error')
			raise_not_found_error()

	elif retrieve_type == 4:
		try:
			# validated_data[related_obj_field_name] = related obj instance 로 변화되었음 
			# updated validated data 과정에서			
			# related_obj_instance = related_obj.objects.get(slug=validated_data[related_obj_field_name].slug)
			# obj_instance = obj.objects.get(slug=validated_data['slug'])
			_kwarg = {f'{second_related_obj_field_name}__{related_obj_field_name}__{obj_field_name}__slug' : validated_data['slug']}
			obj_profile = Profile.objects.filter(**_kwarg)[0]
			# print(obj_profile)
			# _kwarg = {f'{obj_field_name}__slug':validated_data['slug']}
			# print(_kwarg)
			# r_obj = related_obj.objects.filter(**_kwarg)
			# print(r_obj)
			# related_obj_profile = validated_data[related_obj_field_name].profile			
			print('get profile obj 4 called ...')
			return obj_profile		
		except ObjectDoesNotExist:
			print('get profile obj 4 error')
			raise_not_found_error()
		except IndexError:
			print('get profile obj 4 error')
			raise_not_found_error()

def update_obj_exist_check(obj_model_name, _kwarg):
	print('update obj exist check called')
	try:
		obj = obj_model_name.objects.get(**_kwarg)
		# print(obj)
		return obj
	except ObjectDoesNotExist:
		# print(obj_model_name.class_name())
		raise_not_found_error(obj_model_name.class_name())


# def custom_update_or_create(model_name, _kwarg, validated_data):
# 	model_name.objects.update_or_create(**_kwarg, defaults=validated_data)
