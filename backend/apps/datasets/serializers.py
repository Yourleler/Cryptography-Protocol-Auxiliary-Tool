from rest_framework import serializers
from .models import CryptoDataset, DatasetItem, TrainingJob


class DatasetItemSerializer(serializers.ModelSerializer):
    category_display = serializers.CharField(source='get_category_display', read_only=True)

    class Meta:
        model = DatasetItem
        fields = ['id', 'dataset', 'title', 'category', 'category_display', 'instruction',
                  'input_context', 'output', 'source_paper', 'difficulty',
                  'quality_score', 'is_validated', 'created_at']
        read_only_fields = ['id', 'created_at']


class CryptoDatasetSerializer(serializers.ModelSerializer):
    creator_name = serializers.CharField(source='creator.username', read_only=True)
    source_display = serializers.CharField(source='get_source_display', read_only=True)

    class Meta:
        model = CryptoDataset
        fields = ['id', 'name', 'description', 'source', 'source_display', 'source_url',
                  'creator', 'creator_name', 'item_count', 'is_active',
                  'created_at', 'updated_at']
        read_only_fields = ['id', 'creator', 'item_count', 'created_at', 'updated_at']


class TrainingJobSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    model_type_display = serializers.CharField(source='get_model_type_display', read_only=True)
    dataset_name = serializers.CharField(source='dataset.name', read_only=True)
    creator_name = serializers.CharField(source='creator.username', read_only=True)

    class Meta:
        model = TrainingJob
        fields = ['id', 'name', 'model_type', 'model_type_display', 'base_model',
                  'dataset', 'dataset_name', 'creator', 'creator_name',
                  'status', 'status_display', 'epochs', 'batch_size', 'learning_rate',
                  'train_samples', 'current_epoch', 'train_loss', 'eval_score',
                  'output_dir', 'error_message', 'started_at', 'finished_at', 'created_at']
        read_only_fields = ['id', 'creator', 'status', 'train_samples', 'current_epoch',
                           'train_loss', 'eval_score', 'output_dir', 'error_message',
                           'started_at', 'finished_at', 'created_at']
