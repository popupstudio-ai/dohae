from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser 
# from django.core.exceptions import PermissionDenied
from django.core.exceptions import ObjectDoesNotExist
from django.http import Http404


# from rest_framework.exceptions import PermissionDenied
from rest_framework import status
from rest_framework import generics, permissions
from rest_framework import serializers
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, AllowAny


from utils.error_data import ErrorStatus
# from utils.view_utils import get_related_obj
from utils.custom_exceptions import ValidationError
from utils.response_utils import request_success_dict
from utils.permission_utils import (auth_user_profile_obj_check, raise_permission_denied_error)
from utils.view_utils import get_obj_exist_check
from .serializers import (CreateProfileModelSerializer,
							# ProfileModelSerializer,
							) 
from ..utils import get_profile_info_dict
from profiles.models import Profile

User = get_user_model()

class ProfileCreateAPIView(generics.CreateAPIView):
	# serializer_class = CreateProfileModelSerializer

	def post(self, request, *args, **kwargs):
		serializer = CreateProfileModelSerializer(data=request.data, context={'request': request})
		# print(request.user)
		# print(request.user.is_authenticated)
		# print(request.data)
		
		if serializer.is_valid(raise_exception=True):
			serializer.create(serializer.validated_data)
			response_dict = {}
			response_dict.update(request_success_dict)
			# print(request.user)
			# print(request.user.is_authenticated)
			return Response(response_dict, status=status.HTTP_200_OK)
		# print(serializer.errors)
		return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

	

class ProfileDetailAPIView(APIView):

	def get_object(self, slug):		
		# print('get obj called')
		# print(self.request.data)
		# print(self.request.user)
		# print(self.request.auth)

		# main obj exist check and retrieve
		_kwarg = {'slug':slug}
		obj = get_obj_exist_check(Profile, _kwarg)


		#owner check process
		if self.request.user.is_authenticated: 
			if self.request.user.profile == obj:	
				return obj
			else:
				raise_permission_denied_error()
		else:
			raise_permission_denied_error()

		# return obj

	
	def get(self, request, slug, format=None):
		print('get called')
		print(request.data)
		print(request.user)
		print(request.auth)
		profile = self.get_object(slug)

		# profile_info = {'profile_name':profile.name,
		# 				'profile_img':profile.img.url if profile.img else "",
		# 				'profile_phone_number':profile.phone_number, 
		# 				'slug':profile.slug}
		profile_info = get_profile_info_dict(profile)
		# print(profile_info)
		
		context_dict = {}
		context_dict.update(request_success_dict)
		# serializer = ProfileModelSerializer(profile)
		context_dict.update({'data': {'profile': profile_info}})
		# context_dict.update(serializer.data)
		# print(context_dict)
		return Response(context_dict, status=status.HTTP_200_OK)
		# return Response({'message':'okay'})

