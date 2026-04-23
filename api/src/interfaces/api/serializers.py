from rest_framework import serializers
from src.infrastructure.persistence.models import (
    ServerModel, TransactionLogModel, ProcessingLogModel,
    ApplicationLogModel, ExceptionLogModel, TelemetryModel
)


class ServerSerializer(serializers.ModelSerializer):
    class Meta:
        model = ServerModel
        fields = ['id', 'name', 'host', 'port', 'environment', 'description', 'status', 'created_at', 'updated_at']
        read_only_fields = ['id', 'status', 'created_at', 'updated_at']


class TransactionLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = TransactionLogModel
        fields = ['id', 'message', 'duration_ms', 'correlation_id', 'server_id', 'timestamp']


class ProcessingLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProcessingLogModel
        fields = ['id', 'message', 'level', 'module', 'duration_ms', 'timestamp']


class ApplicationLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = ApplicationLogModel
        fields = ['id', 'message', 'level', 'module', 'timestamp']


class ExceptionLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExceptionLogModel
        fields = ['id', 'message', 'exception_type', 'traceback', 'module', 'timestamp']


class TelemetrySerializer(serializers.ModelSerializer):
    class Meta:
        model = TelemetryModel
        fields = ['id', 'ts', 'requests_per_min', 'avg_latency_ms', 'error_rate']
