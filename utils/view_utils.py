from django.core.exceptions import ObjectDoesNotExist
from django.http import Http404

from rest_framework.response import Response
from rest_framework import status

from .custom_exceptions import ValidationError
from .error_data import ErrorStatus
from .serializer_utils import (update_kwarg, get_profile_obj, 
									update_validated_data_related_obj, update_obj_exist_check)
from .permission_utils import (raise_permission_denied_error, raise_not_found_error)


def get_related_obj(related_obj, slug_or_user, is_user_obj):
	# print('get related obj called ...')
	if is_user_obj:
		try:
			# print(slug_or_user)
			obj = related_obj.objects.get(user=slug_or_user)
			return obj
		except related_obj.DoesNotExist:
			status_obj = ErrorStatus['not_found']
			err_dict = {status_obj.code : status_obj.err_name}
			raise ValidationError(err_dict)
	else:
		try:
			obj = related_obj.objects.get(slug=slug_or_user)
			return obj
		except related_obj.DoesNotExist:
			status_obj = ErrorStatus['not_found']
			err_dict = {status_obj.code : status_obj.err_name}
			raise ValidationError(err_dict)

def get_obj_exist_check(obj_model_name, _kwarg):
	try:
		obj = obj_model_name.objects.get(**_kwarg)
		# print(obj)
		return obj
	except ObjectDoesNotExist:
		raise_not_found_error(obj_model_name.class_name())

# def not_owner_permission_denied_response():
# 	status_obj = ErrorStatus['permission_denied']
# 	err_dict = {"code":status_obj.code, "message" : status_obj.err_name}
# 	return Response(err_dict, status=status.HTTP_400_BAD_REQUEST)

