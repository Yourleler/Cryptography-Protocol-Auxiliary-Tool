from rest_framework import serializers
from apps.notes.models import Note


class NoteSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    case_title = serializers.CharField(source='case.title', read_only=True)

    class Meta:
        model = Note
        fields = ['id', 'user', 'username', 'case', 'case_title', 'content', 'created_at', 'updated_at']
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']
