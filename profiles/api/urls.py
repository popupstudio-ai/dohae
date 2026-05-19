from django.urls import path, re_path, include

from .views import (ProfileCreateAPIView, 
					ProfileDetailAPIView,
                    )



app_name = 'profiles'
urlpatterns = [
    re_path(r'^create/$', ProfileCreateAPIView.as_view(), name='create'),
    re_path(r'^(?P<slug>[\w-]+)/', ProfileDetailAPIView.as_view(), name='detail'),
]

