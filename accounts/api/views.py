from .serializers import (AuthSmsModelSerializer,
						AuthEmailModelSerializer,
						CreateUserModelSerializer,
						CreateExpertUserModelSerializer,
						CreateInvestorUserModelSerializer,
						PasswordResetModelSerializer,
						RegisterSerializer,
						GoogleLoginSerializer,
						)						

from django.contrib.auth import get_user_model, login, logout

from rest_framework import status
from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView


from rest_framework.permissions import IsAuthenticated

from profiles.models import Profile
# from accounts.terms_of_service import terms 
from utils.response_utils import request_success_dict
from .serializers import IdValidateModelSerializer

User = get_user_model()

class AuthCreateAPIView(APIView):
	def post(self, request, *args, **kwargs):
		serializer = AuthSmsModelSerializer(data=request.data, context={'request': request})

		# print(request.data)
		# print(request.__dict__['_request'].__dict__)
		
		# request.session['architect_id']='architect100'
		# print(request.session.items())
		# del request.session['architect_id']
		if serializer.is_valid():
			serializer.save()
			# print(serializer.validated_data['user_id'])
			response_dict = {}
			response_dict.update(request_success_dict)
			return Response(response_dict, status=status.HTTP_201_CREATED)
		return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

	def put(self, request, *args, **kwargs):
		# print(self.request)
		serializer = AuthSmsModelSerializer(data=request.data, context={'request': request})

		if serializer.is_valid():
			serializer.save()
			response_dict = {}
			response_dict.update(request_success_dict)
			return Response(response_dict, status=status.HTTP_200_OK)
		return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class EmailAuthCreateAPIView(APIView):
	def post(self, request, *args, **kwargs):
		serializer = AuthEmailModelSerializer(data=request.data, context={'request': request})

		print(request.data)
		# print(request.__dict__['_request'].__dict__)
		
		# request.session['architect_id']='architect100'
		# print(request.session.items())
		# del request.session['architect_id']
		if serializer.is_valid():
			serializer.save()
			# print(serializer.validated_data['user_id'])
			response_dict = {}
			response_dict.update(request_success_dict)
			return Response(response_dict, status=status.HTTP_201_CREATED)
		return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

	def put(self, request, *args, **kwargs):
		# print(self.request)
		serializer = AuthEmailModelSerializer(data=request.data, context={'request': request})
		
		if serializer.is_valid():
			serializer.save()
			user_id = serializer.validated_data.get("user_id")
			print('user_id: ', user_id)
			response_dict = {}
			response_dict.update(request_success_dict)
			response_dict.update({'data':{'user_id':user_id}})	
			return Response(response_dict, status=status.HTTP_200_OK)
		return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserCreateAPIView(generics.CreateAPIView, generics.UpdateAPIView):
		# serializer_class = CreateUserModelSerializer
	def post(self, request, *args, **kwargs):
		serializer = CreateUserModelSerializer(data=request.data, context={'request': request})
		# print(request.data)
		if serializer.is_valid(raise_exception=True):
		# if serializer.is_valid():
			user_obj = serializer.create(serializer.validated_data)
			# print(serializer.data)
			# print(serializer.initial_data)
			print(user_obj.profile.slug)
			response_dict = {}
			response_dict.update(request_success_dict)
			response_dict.update({'data':{'profile_slug':user_obj.profile.slug}})			
			return Response(response_dict, status=status.HTTP_201_CREATED)
		# print(serializer.errors)
		return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class UserUpdateAPIView(generics.CreateAPIView, generics.UpdateAPIView):
		# serializer_class = CreateUserModelSerializer
	def post(self, request, *args, **kwargs):
		serializer = CreateUserModelSerializer(data=request.data, context={'request': request})
		# print(request.data)
		if serializer.is_valid(raise_exception=True):
		# if serializer.is_valid():
			user_obj = serializer.update(serializer.validated_data)
			# print(serializer.data)
			# print(serializer.initial_data)
			response_dict = {}
			response_dict.update(request_success_dict)
			response_dict.update({'data':{'profile_slug':user_obj.profile.slug}})			
			return Response(response_dict, status=status.HTTP_201_CREATED)
		# print(serializer.errors)
		return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class UserDeleteAPIView(APIView):

	def delete(self, request, *args, **kwargs):
		serializer = CreateUserModelSerializer(data=request.data, context={'request': request})
		if serializer.is_valid(raise_exception=True):
			# serializer.update(serializer.validated_data)
			serializer.delete(serializer.validated_data)
			response_dict = {}
			response_dict.update(request_success_dict)
			return Response(response_dict, status=status.HTTP_200_OK)
		# print(serializer.errors)
		return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class ExpertUserCreateAPIView(generics.CreateAPIView, generics.UpdateAPIView):
		# serializer_class = CreateUserModelSerializer
	def post(self, request, *args, **kwargs):
		serializer = CreateExpertUserModelSerializer(data=request.data, context={'request': request})
		# print(request.data)
		if serializer.is_valid(raise_exception=True):
		# if serializer.is_valid():
			user_obj = serializer.create(serializer.validated_data)
			# print(serializer.data)
			# print(serializer.initial_data)
			print(user_obj.profile.slug)
			response_dict = {}
			response_dict.update(request_success_dict)
			response_dict.update({'data':{'profile_slug':user_obj.profile.slug}})			
			return Response(response_dict, status=status.HTTP_201_CREATED)
		# print(serializer.errors)
		return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class InvestorUserCreateAPIView(generics.CreateAPIView,generics.UpdateAPIView):
		# serializer_class = CreateUserModelSerializer
	def post(self, request, *args, **kwargs):
		serializer = CreateInvestorUserModelSerializer(data=request.data, context={'request': request})
		# print(request.data)
		if serializer.is_valid(raise_exception=True):
		# if serializer.is_valid():
			user_obj = serializer.create(serializer.validated_data)
			# print(serializer.data)
			# print(serializer.initial_data)
			print(user_obj.profile.slug)
			response_dict = {}
			response_dict.update(request_success_dict)
			response_dict.update({'data':{'profile_slug':user_obj.profile.slug}})			
			return Response(response_dict, status=status.HTTP_201_CREATED)
		# print(serializer.errors)
		return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class LoginAPIView(APIView):
	def post(self, request, *args, **kwargs):
		print(request.data)
		serializer = CreateUserModelSerializer(data=request.data, context={'request': request})

		if serializer.is_valid():
			user = User.objects.get(user_id=serializer.validated_data['user_id'])
			profile = Profile.objects.get(user=user)
			profile_slug = profile.slug
			# token = self.get_tokens_for_user(user)

			login(request, user)
			print('login api view is authenticated: ',user.is_authenticated)
			response_dict = {}
			response_dict.update(request_success_dict)
			response_dict.update({"data":{'profile_slug':profile_slug}})	
			return Response(response_dict, status=status.HTTP_200_OK)
			# return Response(serializer.data, status=status.HTTP_200_OK)
		return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

	# def get_tokens_for_user(self, user):
	# 	sliding = SlidingToken.for_user(user)
	# 	return str(sliding)	 
class LogoutAPIView(APIView):
	def post(self, request, *args, **kwargs):
		# print(request.data)
		serializer = CreateUserModelSerializer(data=request.data, context={'request': request})

		if serializer.is_valid():
			logout(request)
			print(request.user.is_authenticated)
			
			response_dict = {}
			response_dict.update(request_success_dict)
			# response_dict.update({"data":{'token': token,'profile_slug':profile_slug}})	
			response_dict.update({})	
			return Response(response_dict, status=status.HTTP_200_OK)
			# return Response(serializer.data, status=status.HTTP_200_OK)
		return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class PasswordResetAPIView(APIView):
	def post(self, request, *args, **kwargs):
		serializer = PasswordResetModelSerializer(data=request.data, context={'request': request})
		# print(request.data)
		if serializer.is_valid():
			serializer.save()
			# print(serializer.data)
			response_dict = {}
			response_dict.update(request_success_dict)		
			return Response(response_dict, status=status.HTTP_200_OK)
		return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class IdValidateAPIView(APIView):
	def post(self, request, *args, **kwargs):
		serializer = IdValidateModelSerializer(data=request.data, context={'request': request})
		# print(request.data)
		if serializer.is_valid():
			# serializer.save()
			# print(serializer.data)
			response_dict = {}
			response_dict.update(request_success_dict)
			return Response(response_dict, status=status.HTTP_200_OK)
		return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class RegisterAPIView(generics.CreateAPIView):
	authentication_classes = []
	permission_classes = []
	serializer_class = RegisterSerializer

	def post(self, request, *args, **kwargs):
		serializer = RegisterSerializer(data=request.data)

		if serializer.is_valid(raise_exception=True):
			user_obj = serializer.save()
			return Response({
				'success': True,
				'data': {
					'user_id': user_obj.user_id,
					'license_key': user_obj.license_key,
					'plan': user_obj.plan,
				}
			}, status=status.HTTP_201_CREATED)

		return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class GoogleLoginAPIView(APIView):
	authentication_classes = []
	permission_classes = []

	def post(self, request, *args, **kwargs):
		import uuid as _uuid
		serializer = GoogleLoginSerializer(data=request.data)

		if serializer.is_valid(raise_exception=True):
			info = serializer.google_user_info
			email = info['email']

			# 기존 유저면 바로 로그인, 없으면 자동 가입
			try:
				user = User.objects.get(user_id=email)
			except User.DoesNotExist:
				user = User(
					user_id=email,
					license_key=str(_uuid.uuid4()),
				)
				user.set_unusable_password()
				user.is_active = True
				user.save()
				profile = Profile.objects.create(user=user)
				if info.get('name'):
					profile.name = info['name']
					profile.save()

			login(request, user)
			profile = Profile.objects.get(user=user)

			return Response({
				'success': True,
				'data': {'profile_slug': profile.slug},
			}, status=status.HTTP_200_OK)

		return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

