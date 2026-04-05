from django.urls import path
from apps.prompts import views

urlpatterns = [
    path('public/', views.PublicTemplateListView.as_view(), name='public-templates'),
    path('public/<int:pk>/', views.PublicTemplateDetailView.as_view(), name='public-template-detail'),
    path('manage/', views.TemplateManageView.as_view(), name='template-manage'),
    path('manage/<int:pk>/', views.TemplateDetailManageView.as_view(), name='template-detail-manage'),
    path('audit/<int:pk>/', views.TemplateAuditView.as_view(), name='template-audit'),
    path('use/<int:pk>/', views.TemplateUseView.as_view(), name='template-use'),
    path('evaluations/<int:pk>/', views.TemplateEvaluationView.as_view(), name='template-evaluations'),
]
