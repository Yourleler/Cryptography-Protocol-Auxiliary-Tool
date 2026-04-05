from django.urls import path
from apps.system import views

urlpatterns = [
    path('dashboard/', views.DashboardStatsView.as_view(), name='dashboard-stats'),
    path('audit-logs/', views.AuditLogView.as_view(), name='audit-logs'),
    path('upload/', views.FileUploadView.as_view(), name='file-upload'),
    path('semantic-search/', views.SemanticSearchView.as_view(), name='semantic-search'),
]
