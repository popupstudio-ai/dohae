# import datetime
import uuid

from rest_framework import serializers

from django.contrib.auth import get_user_model, login, logout
from django.contrib.auth.hashers import check_password
from django.core.exceptions import ObjectDoesNotExist
from django.urls import reverse
# from django.utils import timezone


from sms.models import AuthSms
from emails.models import AuthEmail
from profiles.models import Profile
from utils.accounts_utils import (send_sms, send_email, create_html_content, create_html_content_code)
from utils.validator_utils import (obj_duplicate_validator, obj_not_exist_validator,
					empty_value_validator, pair_match_validator,
					min_length_validator, time_limit_validator,
					terms_check_validator,  password_condition_validator,
					password_check_validator, email_auth_info_validator)
from utils.generator_utils import (random_string_generator, unique_account_name_generator)
from utils.custom_exceptions import ValidationError
from utils.error_data import ErrorStatus
from utils.permission_utils import (raise_permission_denied_error, raise_not_found_error)

User = get_user_model()

class AuthSmsModelSerializer(serializers.ModelSerializer):
	ui_title = serializers.CharField(
					required = False,
					allow_blank = True					
				)
	user_id = serializers.CharField(
					required = False,
					allow_blank = True										
				)
	
	class Meta:
		model = AuthSms
		#validator 함수들 data dictionary 순서가 되므로 순서 주의해서 정할 것
		fields = [ 'auth_number', 'phone_number','ui_title', 'user_id' ]	

	def validate(self, data):
		# data 는 request 에 붙어있으면 json dict 로 오고, request 에 안붙어있으면 field name key
		# 가 아예 전송되지 않음 (data retrieval 시 key error 주의) 

		# request 는 view 에서 context data 로 넘어온 것임	
		request_method = self.__dict__['_kwargs']['context']['request'].method
		# if request_method == 'POST':
		# 	print('wrong post')
		if request_method == 'POST' and data['ui_title']=='user_create':
		# if request_method == 'POST':
			print('user create auth called')
			# print(data)
			empty_value_validator(data)
			# obj_duplicate_validator(data, User, lookup_fields=['phone_number'])			
			return data
		elif request_method == 'POST' and data['ui_title']=='pw_reset':
			print('pw reset auth called')
			empty_value_validator(data)
			# obj_not_exist_validator(data, User, lookup_fields=['email'])
			obj_not_exist_validator(data, Profile, lookup_fields=['phone_number'])			
			return data
		elif request_method == 'PUT':
			empty_value_validator(data)
			obj_not_exist_validator(data, AuthSms, lookup_fields=['phone_number', 'auth_number'])
			time_limit_validator(data, AuthSms, lookup_fields=['phone_number', 'auth_number'])
			return data
		else:
			empty_value_validator(data)	
			return data

	def save(self):
		# print(self.validated_data)
		request_method = self.__dict__['_kwargs']['context']['request'].method
		#인증번호 발송 
		if request_method == 'POST':
			print("post auth save method called ...")
			phone_number = self.validated_data.get("phone_number")
			auth_obj, created = AuthSms.objects.get_or_create(phone_number=phone_number)
			auth_obj.is_approved = False
			auth_obj.save()
			send_sms(auth_obj.phone_number, auth_obj.auth_number)
			# print(self.initial_data.get("account"))
			# print(self.data)		
			return auth_obj
		
		#인증번호 확인 
		elif request_method == 'PUT':
			print("put auth save method called ...")
			phone_number = self.validated_data.get("phone_number")
			auth_number = self.validated_data.get("auth_number")
			auth_obj = AuthSms.objects.get(phone_number=phone_number, auth_number=auth_number)
			auth_obj.is_approved = True
			print(auth_obj, auth_obj.is_approved)
			auth_obj.save()
			return auth_obj

class AuthEmailModelSerializer(serializers.ModelSerializer):
	ui_title = serializers.CharField(
					required = False,
					allow_blank = True					
				)
	user_id = serializers.CharField(
					required = False,
					allow_blank = True										
				)
	
	class Meta:
		model = AuthEmail
		#validator 함수들 data dictionary 순서가 되므로 순서 주의해서 정할 것
		fields = [ 'auth_number', 'email','ui_title', 'user_id' ]	

	def validate(self, data):
		# data 는 request 에 붙어있으면 json dict 로 오고, request 에 안붙어있으면 field name key
		# 가 아예 전송되지 않음 (data retrieval 시 key error 주의) 

		# request 는 view 에서 context data 로 넘어온 것임	
		request_method = self.__dict__['_kwargs']['context']['request'].method
		# if request_method == 'POST':
		# 	print('wrong post')
		if request_method == 'POST' and data['ui_title']=='user_create':
		# if request_method == 'POST':
			# print('user create auth called')
			# print(data)
			empty_value_validator(data)
			obj_duplicate_validator(data, User, lookup_fields=['user_id'])			
			return data
		elif request_method == 'POST' and data['ui_title']=='pw_reset':
			# print('pw reset auth called')
			empty_value_validator(data)
			obj_not_exist_validator(data, User, lookup_fields=['user_id'])
			# obj_not_exist_validator(data, Profile, lookup_fields=['email'])			
			return data
		elif request_method == 'POST' and data['ui_title']=='id_retrieve':
			# print('id retrieve auth called')
			empty_value_validator(data)
			# obj_not_exist_validator(data, User, lookup_fields=['email'])
			obj_not_exist_validator(data, User, lookup_fields=['user_id'])			
			return data
		elif request_method == 'PUT':
			empty_value_validator(data)
			obj_not_exist_validator(data, AuthEmail, lookup_fields=['email', 'auth_number'])
			time_limit_validator(data, AuthEmail, lookup_fields=['email', 'auth_number'])
			return data
		else:
			empty_value_validator(data)	
			return data

	def save(self):		
		print('-----------------------------')

		print(self.validated_data)
		request_method = self.__dict__['_kwargs']['context']['request'].method
		
		#인증번호 발송 user create 
		if request_method == 'POST' and self.validated_data['ui_title']=='user_create':
			print("post auth save method called ...")
			email = self.validated_data.get("user_id")
			auth_obj, created = AuthEmail.objects.get_or_create(email=email)
			auth_obj.is_approved = False
			auth_obj.save()

			to_email = email
			subject = "회원가입 인증"
			html_content = create_html_content_code(auth_obj.auth_number)
			send_email(to_email, subject, html_content)	
			return auth_obj
		
		#인증번호 발송 password reset  
		if request_method == 'POST' and self.validated_data['ui_title']=='pw_reset':
			print("post auth save method called ...")
			email = self.validated_data.get("user_id")
			auth_obj, created = AuthEmail.objects.get_or_create(email=email)
			auth_obj.is_approved = False
			auth_obj.save()

			user_obj = User.objects.get(user_id=email)
			print('user obj: ', user_obj)
			to_email = user_obj.user_id
			subject = "비밀번호 변경 인증"
			html_content = create_html_content_code(auth_obj.auth_number)
			send_email(to_email, subject, html_content)	
			return auth_obj
		
		#인증번호 발송 id retrieve  
		if request_method == 'POST' and self.validated_data['ui_title']=='id_retrieve':
			print("post auth save method called ...")
			email = self.validated_data.get("user_id")
			auth_obj, created = AuthEmail.objects.get_or_create(email=email)
			auth_obj.is_approved = False
			auth_obj.save()

			user_obj = User.objects.get(user_id=email)
			print('user obj: ', user_obj)
			to_email = user_obj.user_id
			subject = "아이디 찾기 인증"
			html_content = create_html_content_code(auth_obj.auth_number)
			send_email(to_email, subject, html_content)	
			return auth_obj
		
		#인증번호 확인 
		elif request_method == 'PUT':
			print("put auth save method called ...")
			email = self.validated_data.get("user_id")
			auth_number = self.validated_data.get("auth_number")
			auth_obj = AuthEmail.objects.get(email=email, auth_number=auth_number)
			auth_obj.is_approved = True
			print(auth_obj, auth_obj.is_approved)
			auth_obj.auth_number_check = True
			auth_obj.save()
			return auth_obj

class CreateUserModelSerializer(serializers.ModelSerializer):
	user_id = serializers.CharField(
					required = False,
					allow_blank = True										
				)

	password1 = serializers.CharField(
					required = False,	
					allow_blank = True					
				)
	password2 = serializers.CharField(
					required = False,
					allow_blank = True					
				)
	ui_title = serializers.CharField(
					required = False,
					allow_blank = True					
				)				
	name = serializers.CharField(
					required = False,
					allow_blank = True										
				)
	phone_number = serializers.CharField(
					required = False,
					allow_blank = True										
				)
	profile = serializers.CharField(
	 				required = False, 
	 				allow_blank = True					
	 			)

	
	class Meta:
		model = User
		fields = ['user_id', 'password1', 'password2','ui_title', 'name','phone_number', 'is_service_checked', 'is_data_checked', 'is_personal_info_checked','is_push_checked', 'profile']


	def validate(self, data):
		request_method = self.__dict__['_kwargs']['context']['request'].method
		# print(request_method)
		print('data in validate method: ',data)

		#user create password input validate : phone number, user_id, password1, password2, ui title
		if request_method == 'POST' and data['ui_title']=='user_create':
		# if request_method == 'POST':
			#empty string check			
			empty_value_validator(data)

			# 인증된 전화번호 정보 from authsms 존재하지 않으면 에러
			# obj_not_exist_validator(data, AuthSms, lookup_fields=['phone_number'], optional_boolean_fields_dict={'is_approved':True}) 
			
			# 동일 user_id 유저 존재 
			obj_duplicate_validator(data, User, lookup_fields=['user_id'])

			# password condition validator
			# password_condition_validator(data, lookup_fields=['password1'])

			#비밀번호 일치 validator 넣기
			# pair_match_validator(data, lookup_fields=['password1','password2'])
			return data
		
				#user create password input validate : phone number, user_id, password1, password2, ui title
		
		if request_method == 'POST' and data['ui_title']=='user_update':
			print("validate method, user update block")
			return data
		
		#log in validate : user_id, password1, ui title
		elif request_method == 'POST' and data['ui_title']=='user_login':
			#empty string check
			empty_value_validator(data)
			# 회원 가입 정보 있는지 확인 
			obj_not_exist_validator(data, User, lookup_fields=['user_id'])		
			# print('obj not exist validator passed')		
			# 비밀번호 일치하는지 확인
			password_check_validator(data, User, 'user_id', 'password1')
			# print('password check validator passed')	
			return data 

		
		#log out validate : phone number, ui title
		elif request_method == 'POST' and data['ui_title']=='user_logout':
			#empty string check
			# empty_value_validator(data)
			# 회원 가입 정보 있는지 확인 
			# obj_not_exist_validator(data, User, lookup_fields=['phone_number'])
			return data
		
		elif request_method == 'DELETE':
			print(data)
			#empty value check
			# empty_value_validator(data)
			empty_value_validator(data, lookup_fields=['profile'])

			#account name duplicate check
			# obj_duplicate_validator(data, Profile, lookup_fields=['account_name'])		
			return data

		# elif request_method == 'PUT':
		# 	#empty string check			
		# 	empty_value_validator(data)

		# 	# 인증된 전화번호 정보 from authsms 존재하지 않으면 에러
		# 	obj_not_exist_validator(data, AuthSms, lookup_fields=['phone_number']) 

		# 	# terms check validator
		# 	terms_check_validator(data, lookup_fields=['is_service_checked', 
		# 					'is_data_checked', 'is_location_checked', 'is_push_checked'],
		# 					mandatory_fields=['is_service_checked', 'is_data_checked', 
		# 					'is_location_checked'])
		# 	return data

		else:
			empty_value_validator(data)
			return data

	def create(self, validated_data):		
		user_obj = User(
			user_id=validated_data['user_id'],
		)
		password = random_string_generator(size=8)
		print(password)		
		user_obj.set_password(password)
		user_obj.is_service_checked = True
		user_obj.is_data_checked = True
		user_obj.is_personal_info_checked = True
		# user_obj.is_push_checked = self.validated_data['is_push_checked']
		user_obj.is_active = True
		user_obj.save()
		# print(user)
		profile_obj, created = Profile.objects.get_or_create(user=user_obj)
		# print(profile_obj, created)
		profile_obj.name = validated_data['name']
		profile_obj.phone_number = validated_data['phone_number']
		profile_obj.save()

		to_email = user_obj.user_id
		subject = "로그인 정보"
		request = self.context['request']
		html_content = create_html_content(user_obj.user_id, password, request.build_absolute_uri('/startup/login/'))
		send_email(to_email, subject, html_content)

		return user_obj

	def update(self, validated_data):
		print('create user model serializer update method block')		
		user_obj = User.objects.get(user_id=validated_data['user_id'])
		#user_obj.name = validated_data['name']
		#user_obj.phone_num = validated_data['phone_num']
		#user_obj.save()

		profile_obj = Profile.objects.get(user=user_obj)
		# print(profile_obj, created)
		profile_obj.name = validated_data['name']
		profile_obj.phone_number = validated_data['phone_number']
		profile_obj.save()
		return user_obj

	def delete(self, validated_data):
		request = self.__dict__['_kwargs']['context']['request']
		request_method = self.__dict__['_kwargs']['context']['request'].method
		print('delete called')
		print(validated_data)

		#delete obj exist check 
		#jwt token 이 user obj 가 있는지 자동으로 체크해 줌
		#따라서 profile obj exist 만 체크하면 됨
		try:
			print('try block called')
			profile_obj = Profile.objects.get(slug=validated_data['profile'])
		except ObjectDoesNotExist:
			raise_not_found_error()

		#request.user.profile == obj_profile 확인 후 delete or permission deny
		print(request.user.profile==profile_obj)
		if request.user.profile == profile_obj:
			#위에서 obj exist check 했음
			#try block 안씀
			user_obj = request.user
			print(user_obj)
			user_obj.delete()
		else:
			#owner 아닐 경우 permission deny		
			raise_permission_denied_error()	
	

class CreateExpertUserModelSerializer(serializers.ModelSerializer):
	user_id = serializers.CharField(
					required = False,
					allow_blank = True										
				)

	password1 = serializers.CharField(
					required = False,	
					allow_blank = True					
				)
	password2 = serializers.CharField(
					required = False,
					allow_blank = True					
				)
	auth_number = serializers.CharField(
					required = False,
					allow_blank = True					
				)
	ui_title = serializers.CharField(
					required = False,
					allow_blank = True					
				)				
	name = serializers.CharField(
					required = False,
					allow_blank = True										
				)
	phone_number = serializers.CharField(
					required = False,
					allow_blank = True										
				)
	
	class Meta:
		model = User
		fields = ['user_id', 'password1', 'password2','auth_number','ui_title', 'name','phone_number', 'is_service_checked', 'is_data_checked', 'is_personal_info_checked','is_push_checked']


	def validate(self, data):
		request_method = self.__dict__['_kwargs']['context']['request'].method
		# print(request_method)
		print('data in validate method: ',data)

		#user create password input validate : phone number, user_id, password1, password2, ui title
		if request_method == 'POST' and data['ui_title']=='user_create':
		# if request_method == 'POST':
			#empty string check			
			empty_value_validator(data)

			# 인증된 전화번호 정보 from authsms 존재하지 않으면 에러
			# obj_not_exist_validator(data, AuthSms, lookup_fields=['phone_number'], optional_boolean_fields_dict={'is_approved':True})
			 
			# 인증된 이메일 정보 from authemail 존재하지 않으면 에러				
			email = data['user_id']
			auth_number = data['auth_number']
			email_auth_info_validator(AuthEmail, email, auth_number) 
			
			# 동일 user_id 유저 존재 
			obj_duplicate_validator(data, User, lookup_fields=['user_id'])

			# password condition validator
			password_condition_validator(data, lookup_fields=['password1'])

			#비밀번호 일치 validator 넣기
			pair_match_validator(data, lookup_fields=['password1','password2'])
			return data
		
		#log in validate : user_id, password1, ui title
		elif request_method == 'POST' and data['ui_title']=='user_login':
			#empty string check
			empty_value_validator(data)
			# 회원 가입 정보 있는지 확인 
			obj_not_exist_validator(data, User, lookup_fields=['user_id'])		
			# print('obj not exist validator passed')		
			# 비밀번호 일치하는지 확인
			password_check_validator(data, User, 'user_id', 'password1')
			# print('password check validator passed')	
			return data 

		
		#log out validate : phone number, ui title
		elif request_method == 'POST' and data['ui_title']=='user_logout':
			#empty string check
			# empty_value_validator(data)
			# 회원 가입 정보 있는지 확인 
			# obj_not_exist_validator(data, User, lookup_fields=['phone_number'])
			return data

		else:
			empty_value_validator(data)
			return data

	def create(self, validated_data):		
		user_obj = User(
			user_id=validated_data['user_id'],
		)
		user_obj.set_password(validated_data["password1"])
		user_obj.is_service_checked = True
		user_obj.is_data_checked = True
		user_obj.is_personal_info_checked = True
		# user_obj.is_push_checked = self.validated_data['is_push_checked']
		user_obj.is_active = True
		user_obj.save()
		# print(user)
		profile_obj, created = Profile.objects.get_or_create(user=user_obj)
		# print(profile_obj, created)
		profile_obj.name = validated_data['name']
		profile_obj.phone_number = validated_data['phone_number']
		profile_obj.save()

		auth_obj = AuthEmail.objects.get(email=validated_data['user_id'])
		# print(auth_obj, auth_obj.is_approved)
		auth_obj.is_approved=False
		auth_obj.save()

		return user_obj



class CreateInvestorUserModelSerializer(serializers.ModelSerializer):
	user_id = serializers.CharField(
					required = False,
					allow_blank = True										
				)

	password1 = serializers.CharField(
					required = False,	
					allow_blank = True					
				)
	password2 = serializers.CharField(
					required = False,
					allow_blank = True					
				)
	auth_number = serializers.CharField(
					required = False,
					allow_blank = True					
				)
	ui_title = serializers.CharField(
					required = False,
					allow_blank = True					
				)				
	name = serializers.CharField(
					required = False,
					allow_blank = True										
				)
	phone_number = serializers.CharField(
					required = False,
					allow_blank = True										
				)
	
	class Meta:
		model = User
		fields = ['user_id', 'password1', 'password2','auth_number','ui_title', 'name','phone_number', 'is_service_checked', 'is_data_checked', 'is_personal_info_checked','is_push_checked']


	def validate(self, data):
		request_method = self.__dict__['_kwargs']['context']['request'].method
		# print(request_method)
		print('data in validate method: ',data)

		#user create password input validate : phone number, user_id, password1, password2, ui title
		if request_method == 'POST' and data['ui_title']=='user_create':
		# if request_method == 'POST':
			#empty string check			
			empty_value_validator(data)

			# 인증된 전화번호 정보 from authsms 존재하지 않으면 에러
			# obj_not_exist_validator(data, AuthSms, lookup_fields=['phone_number'], optional_boolean_fields_dict={'is_approved':True})

			# 인증된 이메일 정보 from authemail 존재하지 않으면 에러				
			email = data['user_id']
			auth_number = data['auth_number']
			email_auth_info_validator(AuthEmail, email, auth_number)
			
			# 동일 user_id 유저 존재 
			obj_duplicate_validator(data, User, lookup_fields=['user_id'])

			# password condition validator
			password_condition_validator(data, lookup_fields=['password1'])

			#비밀번호 일치 validator 넣기
			pair_match_validator(data, lookup_fields=['password1','password2'])
			return data
		
		#log in validate : user_id, password1, ui title
		elif request_method == 'POST' and data['ui_title']=='user_login':
			#empty string check
			empty_value_validator(data)
			# 회원 가입 정보 있는지 확인 
			obj_not_exist_validator(data, User, lookup_fields=['user_id'])		
			# print('obj not exist validator passed')		
			# 비밀번호 일치하는지 확인
			password_check_validator(data, User, 'user_id', 'password1')
			# print('password check validator passed')	
			return data 

		
		#log out validate : phone number, ui title
		elif request_method == 'POST' and data['ui_title']=='user_logout':
			#empty string check
			# empty_value_validator(data)
			# 회원 가입 정보 있는지 확인 
			# obj_not_exist_validator(data, User, lookup_fields=['phone_number'])
			return data

		else:
			empty_value_validator(data)
			return data

	def create(self, validated_data):		
		user_obj = User(
			user_id=validated_data['user_id'],
		)
		user_obj.set_password(validated_data["password1"])
		user_obj.is_service_checked = True
		user_obj.is_data_checked = True
		user_obj.is_personal_info_checked = True
		# user_obj.is_push_checked = self.validated_data['is_push_checked']
		user_obj.is_active = True
		user_obj.save()
		# print(user)
		profile_obj, created = Profile.objects.get_or_create(user=user_obj)
		# print(profile_obj, created)
		profile_obj.name = validated_data['name']
		profile_obj.phone_number = validated_data['phone_number']
		profile_obj.save()

		auth_obj = AuthEmail.objects.get(email=validated_data['user_id'])
		# print(auth_obj, auth_obj.is_approved)
		auth_obj.is_approved=False
		auth_obj.save()

		return user_obj



class IdValidateModelSerializer(serializers.ModelSerializer):
	user_id = serializers.CharField(
					required = False,
					allow_blank = True										
				)

	class Meta:
		model = User
		fields = ['user_id']
	
	def validate(self, data):
		request_method = self.__dict__['_kwargs']['context']['request'].method

		if request_method == 'POST':
			# 동일 user_id 유저 존재 
			obj_duplicate_validator(data, User, lookup_fields=['user_id'])
			return data



class PasswordResetModelSerializer(serializers.ModelSerializer):
	email = serializers.CharField(
					required = False,
					allow_blank = True					
				)
	user_id = serializers.CharField(
					required = False,
					allow_blank = True					
				)
	password1 = serializers.CharField(
					required = False,
					allow_blank = True					
				)
	password2 = serializers.CharField(
					required = False,
					allow_blank = True					
				)   
	
	class Meta:
		model = User
		fields = ['email','user_id', 'password1', 'password2' ]

	def validate(self, data):
		request_method = self.__dict__['_kwargs']['context']['request'].method
		
		if request_method == 'POST':
			#empty string check			
			empty_value_validator(data)

			# 인증된 전화번호 정보 from authemail 존재하지 않으면 에러
			obj_not_exist_validator(data, AuthEmail, lookup_fields=['email'], optional_boolean_fields_dict={'is_approved':True}) 
			
			# 유저 정보 존재하지 않음 
			obj_not_exist_validator(data, User, lookup_fields=['user_id']) 
			# password length validator
			# min_length_validator(data, lookup_fields=['password1'])

			# password condition validator
			password_condition_validator(data, lookup_fields=['password1'])

			#비밀번호 일치 validator 넣기
			pair_match_validator(data, lookup_fields=['password1','password2'])
			return data
	
	def save(self):
		user_id = self.validated_data.get("user_id")		
		user = User.objects.get(user_id=user_id)
		user.set_password(self.validated_data["password1"])
		user.save()
		email = self.validated_data.get("email")
		auth_obj = AuthEmail.objects.get(email=email)
		# print(auth_obj, auth_obj.is_approved)
		auth_obj.is_approved=False
		auth_obj.save()
		return user


class RegisterSerializer(serializers.Serializer):
	user_id = serializers.CharField(required=True)
	password = serializers.CharField(required=True, write_only=True)
	password_confirm = serializers.CharField(required=True, write_only=True)
	company_name = serializers.CharField(required=False, default='', allow_blank=True)

	def validate(self, data):
		# 이메일 인증 완료 확인 (pre_save가 auth_number를 재생성하므로 is_approved만 확인)
		try:
			auth_obj = AuthEmail.objects.get(email=data['user_id'])
			if not auth_obj.is_approved:
				raise ValidationError({"code": "4002", "message": "email_is_approved_not_exist"})
		except AuthEmail.DoesNotExist:
			raise ValidationError({"code": "4002", "message": "auth_email_not_exist"})

		# 동일 user_id 중복 체크
		obj_duplicate_validator(data, User, lookup_fields=['user_id'])

		# 비밀번호 조건 확인 (8자+영문+숫자+특수문자)
		password_condition_validator(data, lookup_fields=['password'])

		# 비밀번호 일치 확인
		if data['password'] != data['password_confirm']:
			raise ValidationError({"code": "400", "message": "password_password_confirm_pair_not_match"})

		return data

	def create(self, validated_data):
		user_obj = User(
			user_id=validated_data['user_id'],
			company_name=validated_data.get('company_name', ''),
			license_key=str(uuid.uuid4()),
		)
		user_obj.set_password(validated_data['password'])
		user_obj.is_active = True
		user_obj.save()

		Profile.objects.get_or_create(user=user_obj)

		# 가입 성공 후 AuthEmail.is_approved 리셋
		auth_obj = AuthEmail.objects.get(email=validated_data['user_id'])
		auth_obj.is_approved = False
		auth_obj.save()

		return user_obj


class GoogleLoginSerializer(serializers.Serializer):
	credential = serializers.CharField(required=True)

	def validate_credential(self, value):
		from google.oauth2 import id_token
		from google.auth.transport import requests as google_requests
		from django.conf import settings

		try:
			idinfo = id_token.verify_oauth2_token(
				value,
				google_requests.Request(),
				settings.GOOGLE_OAUTH_CLIENT_ID,
			)
		except ValueError:
			raise serializers.ValidationError('Google ID 토큰이 유효하지 않습니다.')

		if not idinfo.get('email_verified'):
			raise serializers.ValidationError('이메일이 인증되지 않은 Google 계정입니다.')

		self.google_user_info = {
			'email': idinfo['email'],
			'name': idinfo.get('name', ''),
			'picture': idinfo.get('picture', ''),
		}
		return value

