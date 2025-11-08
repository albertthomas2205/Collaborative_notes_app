from django.shortcuts import get_object_or_404
from django.db.models import Q
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from django.core.paginator import Paginator
from .models import Note, NoteVersion
from .serializers import NoteSerializer, NoteVersionSerializer, RegisterSerializer
from rest_framework_simplejwt.tokens import RefreshToken
import redis
from django.contrib.auth.models import User
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.core.cache import cache
from django.db import transaction
from .models import Note, NoteVersion
from .serializers import NoteSerializer, NoteVersionSerializer
from .pagination import CachedPagination
r = redis.Redis()  # Ensure Redis server is running

# ----------------- JWT APIs -----------------
class RegisterView(APIView):
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message":"User registered successfully"}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class LoginView(APIView):
    def post(self, request):
        from django.contrib.auth import authenticate
        username = request.data.get('username')
        password = request.data.get('password')
        user = authenticate(username=username, password=password)
        if user:
            refresh = RefreshToken.for_user(user)
            return Response({ 'username':user.username,  'access':str(refresh.access_token), 'refresh':str(refresh)})
        return Response({'error':'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)

# ----------------- Notes API -----------------
class NoteViewSet(viewsets.ModelViewSet):
    serializer_class = NoteSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Note.objects.filter(Q(owner=self.request.user)|Q(collaborators=self.request.user)).distinct()

    def perform_create(self, serializer):
        note = serializer.save(owner=self.request.user)
        NoteVersion.objects.create(note=note, content=note.content, updated_by=self.request.user)

    def perform_update(self, serializer):
        note = self.get_object()
        client_version = self.request.data.get('version')
        if client_version is None or int(client_version)!=note.version:
            return Response({"error":"Conflict detected. Version mismatch."}, status=409)
        note.version +=1
        serializer.save(version=note.version)
        NoteVersion.objects.create(note=note, content=note.content, updated_by=self.request.user)
        # Broadcast using Redis pub/sub
        r.publish(f'note_{note.id}', note.content)

    @action(detail=True, methods=['get'])
    def versions(self, request, pk=None):
        note = self.get_object()
        page_number = int(request.query_params.get('page',1))
        cache_key = f'note_{note.id}_versions_page_{page_number}'
        cached = r.get(cache_key)
        if cached:
            return Response(eval(cached))
        paginator = Paginator(note.versions.all(),5)
        page = paginator.get_page(page_number)
        serializer = NoteVersionSerializer(page, many=True)
        r.setex(cache_key, 60, str(serializer.data))
        return Response(serializer.data)





class NoteListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        notes = Note.objects.filter(owner=request.user) | Note.objects.filter(collaborators=request.user)
        serializer = NoteSerializer(notes.distinct(), many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = NoteSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(owner=request.user)
            return Response(serializer.data, status=201)
        return Response(serializer.errors, status=400)


class NoteDetailView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request, note_id):
        try:
            note = Note.objects.get(id=note_id)
        except Note.DoesNotExist:
            return Response({"error": "Note not found"}, status=404)
        
        serializer = NoteSerializer(note)
        return Response(serializer.data)


    @transaction.atomic
    def put(self, request,  note_id):
        note = get_object_or_404(Note, pk= note_id)
        if request.user != note.owner and request.user not in note.collaborators.all():
            return Response({"detail": "Not authorized"}, status=403)

        serializer = NoteSerializer(note, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            # Create version
            NoteVersion.objects.create(
                note=note, content=serializer.validated_data.get('content', note.content),
                updated_by=request.user
            )
            return Response(serializer.data)
        return Response(serializer.errors, status=400)

class NoteVersionListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, note_id):
        page_number = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 5))

        cache_key = f"note_{note_id}_versions_page_{page_number}_{page_size}"
        cached = cache.get(cache_key)
        if cached:
            return Response(cached)

        note = get_object_or_404(Note, pk=note_id)

        # Fetch versions ordered newest first
        versions_qs = note.versions.all().order_by('-updated_at')

        paginator = Paginator(versions_qs, page_size)
        page_obj = paginator.get_page(page_number)
        serializer = NoteVersionSerializer(page_obj, many=True)

        response_data = {
            'count': paginator.count,
            'total_pages': paginator.num_pages,
            'current_page': page_obj.number,
            'next': page_obj.next_page_number() if page_obj.has_next() else None,
            'previous': page_obj.previous_page_number() if page_obj.has_previous() else None,
            'results': serializer.data
        }

        # Cache for 60 seconds
        cache.set(cache_key, response_data, timeout=60)

        return Response(response_data)

    
class ShareNoteView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, note_id):
        try:
            note = Note.objects.get(id=note_id, owner=request.user)
        except Note.DoesNotExist:
            return Response({'error': 'Note not found or not owned by you'}, status=status.HTTP_404_NOT_FOUND)

        username = request.data.get('collaborator')
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)

        note.collaborators.add(user)
        return Response({'message': f'{username} added as collaborator'}, status=status.HTTP_200_OK)


