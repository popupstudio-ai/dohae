from django.shortcuts import get_object_or_404
from django.views.generic import TemplateView

from .models import Project


class ProjectDashboardView(TemplateView):
    model = Project
    template_name = 'projects/project_dashboard.html'

    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['projects'] = Project.objects.all()
        return context


class ProjectDetailView(TemplateView):
    template_name = 'projects/project_detail.html'

    def get(self, request, *args, **kwargs):
        self.project = get_object_or_404(Project, slug=kwargs.get('slug'))
        return super().get(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['project'] = self.project
        return context
