from django.core.exceptions import ObjectDoesNotExist

from profiles.models import Profile
from .error_data import ErrorStatus
from .custom_exceptions import ValidationError

def auth_user_profile_obj_check(request, validated_data):
	try:
		profile_obj = Profile.objects.get(slug=validated_data['profile'])
		if request.user.profile != profile_obj:
			status_obj = ErrorStatus['permission_denied']
			err_dict = {"code":status_obj.code, "message" : status_obj.err_name}
			raise ValidationError(err_dict)
	except ObjectDoesNotExist:
		status_obj = ErrorStatus['not_found']
		err_dict = {"code":status_obj.code, "message" : "profile" + "_" + status_obj.err_name}
		raise ValidationError(err_dict) 

def raise_permission_denied_error():
	status_obj = ErrorStatus['permission_denied']
	err_dict = {"code":status_obj.code, "message" : status_obj.err_name}
	raise ValidationError(err_dict)		

def raise_not_found_error(model_name=None):
	status_obj = ErrorStatus['not_found']
	if model_name is not None:
		err_dict = {"code":status_obj.code, "message" : model_name + "_" + status_obj.err_name}
	else:
		err_dict = {"code":status_obj.code, "message" : status_obj.err_name}
	raise ValidationError(err_dict)