from django.urls import path
from apps.notes import views

urlpatterns = [
    path('', views.NoteListView.as_view(), name='notes'),
    path('<int:pk>/', views.NoteDetailView.as_view(), name='note-detail'),
    path('case/<int:case_id>/', views.CaseNotesView.as_view(), name='case-notes'),
]
