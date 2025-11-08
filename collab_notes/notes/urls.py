from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import RegisterView, LoginView
from . import views
from django.shortcuts import render


urlpatterns = [
    # Templates
   
    path('', lambda request: render(request, 'login.html'), name='login'),
    path('notes_list/', lambda request: render(request, 'notes.html'), name='notes_list'),
    path('register/', lambda request: render(request, 'register.html'), name='register'),


    # JWT APIs
    path('api/register/', RegisterView.as_view(), name='api_register'),
    path('api/login/', LoginView.as_view(), name='api_login'),
    
    # Notes APIs
    path('api/notes/', views.NoteListCreateView.as_view(), name='note-list'),
    path('api/notes/<int:note_id>/', views.NoteDetailView.as_view(), name='note-detail'),
    path('api/notes/<int:note_id>/versions/', views.NoteVersionListView.as_view(), name='note-versions'),
    path('api/notes/<int:note_id>/share/', views.ShareNoteView.as_view(), name='note-share'),


]


