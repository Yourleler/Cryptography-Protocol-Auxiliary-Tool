from rest_framework import serializers
from apps.cases.models import ProofCase, Favorite


class ProofCaseSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source='author.username', read_only=True)
    is_favorited = serializers.SerializerMethodField()

    class Meta:
        model = ProofCase
        fields = ['id', 'title', 'description', 'content', 'proof_type', 'background',
                   'logic_framework', 'applicable_scenario', 'key_points', 'cover_image',
                   'author', 'author_name', 'status', 'view_count', 'is_favorited',
                   'created_at', 'updated_at']
        read_only_fields = ['id', 'author', 'view_count', 'created_at', 'updated_at']

    def get_is_favorited(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return Favorite.objects.filter(user=request.user, target_type='case', target_id=obj.id).exists()
        return False


class ProofCaseListSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source='author.username', read_only=True)

    class Meta:
        model = ProofCase
        fields = ['id', 'title', 'description', 'proof_type', 'cover_image',
                   'author_name', 'status', 'view_count', 'created_at']


class FavoriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Favorite
        fields = ['id', 'user', 'target_type', 'target_id', 'created_at']
        read_only_fields = ['id', 'user', 'created_at']
