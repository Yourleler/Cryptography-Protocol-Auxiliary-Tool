from rest_framework import serializers
from apps.system.models import AuditLog


class AuditLogSerializer(serializers.ModelSerializer):
    operator_name = serializers.CharField(source='operator.username', read_only=True, default='')

    class Meta:
        model = AuditLog
        fields = ['id', 'operator', 'operator_name', 'action', 'target_type',
                   'target_id', 'detail', 'ip_address', 'created_at']
