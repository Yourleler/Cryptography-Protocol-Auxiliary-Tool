from rest_framework import serializers
from apps.proofs.models import ProofGeneration, ProofValidation


class ProofGenerationSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    template_name = serializers.CharField(source='prompt_template.name', read_only=True, default='')

    class Meta:
        model = ProofGeneration
        fields = ['id', 'user', 'username', 'input_text', 'output_text', 'prompt_template',
                   'template_name', 'status', 'model_name', 'token_count', 'created_at']
        read_only_fields = ['id', 'user', 'output_text', 'status', 'token_count', 'created_at']


class ProofValidationSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = ProofValidation
        fields = ['id', 'proof_generation', 'user', 'username', 'input_proof',
                   'issues_found', 'suggestions', 'result', 'created_at']
        read_only_fields = ['id', 'user', 'issues_found', 'suggestions', 'result', 'created_at']
