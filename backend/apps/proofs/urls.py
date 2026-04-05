from django.urls import path
from apps.proofs import views

urlpatterns = [
    path('generate/', views.ProofGenerateView.as_view(), name='proof-generate'),
    path('validate/', views.ProofValidateView.as_view(), name='proof-validate'),
    path('history/', views.ProofHistoryView.as_view(), name='proof-history'),
    path('validations/', views.ValidationHistoryView.as_view(), name='validation-history'),
    path('analytics/', views.ModelAnalyticsView.as_view(), name='model-analytics'),
    path('task-status/<str:task_type>/<int:task_id>/', views.ProofTaskStatusView.as_view(), name='proof-task-status'),
]
