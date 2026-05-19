from rest_framework import generics
from rest_framework.response import Response

from projects.models import Project
from .serializers import ProjectCreateSerializer


class ProjectCreateAPIView(generics.CreateAPIView):
    serializer_class = ProjectCreateSerializer

    def post(self, request, *args, **kwargs):
        serializer = ProjectCreateSerializer(data=request.data)

        if serializer.is_valid(raise_exception=True):
            project = serializer.save()
            return Response({
                'slug': project.slug,
                'name': project.name,
            })
