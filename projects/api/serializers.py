from rest_framework import serializers

from projects.models import Project


class ProjectCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = ['id', 'slug', 'name', 'description', 'active', 'timestamp', 'updated']
        read_only_fields = ['id', 'slug', 'timestamp', 'updated']
