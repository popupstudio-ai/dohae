from PIL import Image

from rest_framework import serializers

from django.contrib.auth import get_user_model
# from django.contrib.auth.hashers import check_password
from django.core.exceptions import ObjectDoesNotExist
# from django.utils import timezone

# from sms.models import AuthSms
from profiles.models import Profile

from utils.validator_utils import (obj_duplicate_validator, empty_value_validator)
from utils.serializer_utils import (update_kwarg, get_profile_obj, update_obj_exist_check)
from utils.permission_utils import (raise_permission_denied_error,
									auth_user_profile_obj_check
								)
from utils.error_data import ErrorStatus
from utils.custom_exceptions import ValidationError

User = get_user_model()


class CreateProfileModelSerializer(serializers.ModelSerializer):
	profile = serializers.CharField(
	 				required = False, 
	 				allow_blank = True					
	 			)
	slug = serializers.CharField(
					required = False, 
					allow_blank = True					
				)

	
	class Meta:
		model = Profile
		fields = ['profile','slug','name']


	def validate(self, data):
		request = self.__dict__['_kwargs']['context']['request']
		request_method = self.__dict__['_kwargs']['context']['request'].method

		# profile create : phone number, account name, introduction, account_img, website_url
		# if request_method == 'POST' and data['ui_title']=='user_create':
		if request_method == 'POST':
			#empty value check
			empty_value_validator(data, lookup_fields=['profile','slug'])
			# print(data)
			#account name duplicate check
			# if request.user.profile.name != data['nick_name']:
			# 	obj_duplicate_validator(data, Profile, lookup_fields=['nick_name'])
			# print(data)
			# print(data['phone_number'])			
			return data

	def create(self, validated_data):
		request = self.__dict__['_kwargs']['context']['request']
		request_method = self.__dict__['_kwargs']['context']['request'].method		

		# profile check process
		# serializer field 에 profile 이 있고, token 을 보낼 경우 항상 check 하기
		# 체크안하면 request.user.profile 과 data profile 이 다를 경우에도 create process 가 진행이 됨
		# request.user.profile == profile check
		auth_user_profile_obj_check(request, validated_data)

		#나중에 main object look up 할때 쓰일 dict
		_kwarg = update_kwarg('slug', validated_data)
		# print(_kwarg)
		_kwarg_value = list(_kwarg.values())[0]
		# print(_kwarg_value)
		
		#create process 와 update process 분리

		#create process 
		#update process 만 진행할 경우 empty value validator 에 slug 을 추가하면 됨 
		if _kwarg_value == "" or _kwarg_value == None:
			# print(validated_data)
			obj, created = Profile.objects.update_or_create(**_kwarg, defaults=validated_data)	
		
		#update process 
		#update process 만 진행할 경우 empty value validator 에 slug 을 추가하기
		else:
			#owner check process 
			
			#update obj exist check 
			update_obj_exist_check(Profile, _kwarg)

			#getting obj profile
			obj_profile = get_profile_obj(1, obj_field_name='profile', validated_data=validated_data)
			# print(obj_profile)
			
			#request.user.profile == obj_profile 확인 후 udpate or permission deny
			# print(request.user.profile)
			# print(request.user.profile == obj_profile)
			if request.user.profile == obj_profile:
				#update obj 
				obj, created = Profile.objects.update_or_create(**_kwarg, defaults=validated_data)

			else:
				#owner 아닐 경우 permission deny		
				raise_permission_denied_error()

		return obj		

