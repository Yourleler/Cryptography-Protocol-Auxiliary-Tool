from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/users/', include('apps.users.urls')),
    path('api/cases/', include('apps.cases.urls')),
    path('api/prompts/', include('apps.prompts.urls')),
    path('api/proofs/', include('apps.proofs.urls')),
    path('api/notes/', include('apps.notes.urls')),
    path('api/system/', include('apps.system.urls')),
    path('api/datasets/', include('apps.datasets.urls')),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# SPA 回退: 将所有未匹配的路由转发到 index.html
urlpatterns += [
    re_path(r'^(?!api/|admin/|uploads/|static/).*$',
            TemplateView.as_view(template_name='index.html'),
            name='spa-fallback'),
]
