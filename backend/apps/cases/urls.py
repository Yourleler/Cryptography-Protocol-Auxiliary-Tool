from django.urls import path
from apps.cases import views

urlpatterns = [
    path('public/', views.PublicCaseListView.as_view(), name='public-cases'),
    path('public/<int:pk>/', views.PublicCaseDetailView.as_view(), name='public-case-detail'),
    path('manage/', views.CaseManageView.as_view(), name='case-manage'),
    path('manage/<int:pk>/', views.CaseDetailManageView.as_view(), name='case-detail-manage'),
    path('audit/<int:pk>/', views.CaseAuditView.as_view(), name='case-audit'),
    path('favorites/', views.FavoriteView.as_view(), name='favorites'),
]
