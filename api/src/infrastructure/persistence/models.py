from django.db import models
import uuid


class ServerModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    name = models.CharField(max_length=255)
    host = models.CharField(max_length=255)
    port = models.IntegerField(default=22)
    environment = models.CharField(max_length=50, default='production')
    description = models.TextField(blank=True)
    status = models.CharField(max_length=50, default='unknown')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = 'persistence'
        db_table = 'servers'
        ordering = ['name']


class TransactionLogModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    message = models.TextField()
    duration_ms = models.FloatField(null=True, blank=True)
    correlation_id = models.CharField(max_length=255, blank=True)
    server = models.ForeignKey(ServerModel, null=True, blank=True, on_delete=models.SET_NULL)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = 'persistence'
        db_table = 'transaction_logs'
        ordering = ['-timestamp']


class ProcessingLogModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    message = models.TextField()
    level = models.CharField(max_length=20, default='INFO')
    module = models.CharField(max_length=255, blank=True)
    duration_ms = models.FloatField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = 'persistence'
        db_table = 'processing_logs'
        ordering = ['-timestamp']


class ApplicationLogModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    message = models.TextField()
    level = models.CharField(max_length=20, default='INFO')
    module = models.CharField(max_length=255, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = 'persistence'
        db_table = 'application_logs'
        ordering = ['-timestamp']


class ExceptionLogModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    message = models.TextField()
    exception_type = models.CharField(max_length=255)
    traceback = models.TextField(blank=True)
    module = models.CharField(max_length=255, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = 'persistence'
        db_table = 'exception_logs'
        ordering = ['-timestamp']


class TelemetryModel(models.Model):
    id = models.BigAutoField(primary_key=True)
    ts = models.DateTimeField(auto_now_add=True)
    requests_per_min = models.FloatField(default=0)
    avg_latency_ms = models.FloatField(default=0)
    error_rate = models.FloatField(default=0)

    class Meta:
        app_label = 'persistence'
        db_table = 'telemetry'
        ordering = ['-ts']
