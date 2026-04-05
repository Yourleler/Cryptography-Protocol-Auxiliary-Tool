from django.urls import path
from apps.users import views

urlpatterns = [
    path('register/', views.RegisterView.as_view(), name='register'),
    path('login/', views.LoginView.as_view(), name='login'),
    path('profile/', views.ProfileView.as_view(), name='profile'),
    path('avatar/', views.AvatarUploadView.as_view(), name='avatar-upload'),
    path('change-password/', views.ChangePasswordView.as_view(), name='change-password'),
    path('developer/apply/', views.DeveloperApplyView.as_view(), name='developer-apply'),
    path('manage/', views.UserManageView.as_view(), name='user-manage'),
    path('manage/<int:pk>/status/', views.UserStatusView.as_view(), name='user-status'),
    path('developer/applications/', views.DevApplicationManageView.as_view(), name='dev-applications'),
    path('developer/applications/<int:pk>/', views.DevApplicationManageView.as_view(), name='dev-application-detail'),
]
