from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Note, NoteVersion

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    def create(self, validated_data):
        user = User(username=validated_data['username'], email=validated_data.get('email',''))
        user.set_password(validated_data['password'])
        user.save()
        return user

class NoteSerializer(serializers.ModelSerializer):
    owner = serializers.ReadOnlyField(source='owner.username')
    collaborators = serializers.SlugRelatedField(
        many=True, slug_field='username', queryset=User.objects.all(), required=False
    )

    class Meta:
        model = Note
        fields = ['id', 'title', 'content', 'owner', 'collaborators', 'last_updated', 'version']


class NoteVersionSerializer(serializers.ModelSerializer):
    updated_by = serializers.StringRelatedField()

    class Meta:
        model = NoteVersion
        fields = ['id', 'content', 'updated_by', 'updated_at']
