from django.urls import path
from . import views

urlpatterns = [
    path('', views.DatasetListView.as_view(), name='dataset-list'),
    path('<int:pk>/', views.DatasetDetailView.as_view(), name='dataset-detail'),
    path('<int:pk>/items/', views.DatasetItemView.as_view(), name='dataset-items'),
    path('<int:pk>/items/<int:item_id>/', views.DatasetItemView.as_view(), name='dataset-item-detail'),
    path('<int:pk>/import/', views.DatasetImportView.as_view(), name='dataset-import'),
    path('<int:pk>/seed/', views.DatasetSeedView.as_view(), name='dataset-seed'),
    path('training-jobs/', views.TrainingJobListView.as_view(), name='training-job-list'),
    path('training-jobs/<int:pk>/', views.TrainingJobDetailView.as_view(), name='training-job-detail'),
    path('training-jobs/<int:pk>/start/', views.TrainingJobStartView.as_view(), name='training-job-start'),
]
