from rest_framework import serializers
from apps.prompts.models import PromptTemplate, TemplateEvaluation


class PromptTemplateSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source='author.username', read_only=True)
    avg_score = serializers.SerializerMethodField()

    class Meta:
        model = PromptTemplate
        fields = ['id', 'name', 'description', 'content', 'proof_type', 'category',
                   'author', 'author_name', 'status', 'usage_count', 'avg_score',
                   'created_at', 'updated_at']
        read_only_fields = ['id', 'author', 'usage_count', 'created_at', 'updated_at']

    def get_avg_score(self, obj):
        evals = obj.evaluations.all()
        if evals.exists():
            return round(sum(e.score for e in evals) / evals.count(), 1)
        return 0


class PromptTemplateListSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source='author.username', read_only=True)

    class Meta:
        model = PromptTemplate
        fields = ['id', 'name', 'description', 'proof_type', 'category',
                   'author_name', 'status', 'usage_count', 'created_at']


class TemplateEvaluationSerializer(serializers.ModelSerializer):
    evaluator_name = serializers.CharField(source='evaluator.username', read_only=True)

    class Meta:
        model = TemplateEvaluation
        fields = ['id', 'template', 'evaluator', 'evaluator_name', 'score',
                   'accuracy_rate', 'comment', 'created_at']
        read_only_fields = ['id', 'evaluator', 'created_at']
