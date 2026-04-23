from django.db import migrations, models
import django.db.models.deletion
import uuid


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name='ServerModel',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, primary_key=True, serialize=False)),
                ('name', models.CharField(max_length=255)),
                ('host', models.CharField(max_length=255)),
                ('port', models.IntegerField(default=22)),
                ('environment', models.CharField(default='production', max_length=50)),
                ('description', models.TextField(blank=True)),
                ('status', models.CharField(default='unknown', max_length=50)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
            options={'db_table': 'servers', 'ordering': ['name']},
        ),
        migrations.CreateModel(
            name='TransactionLogModel',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, primary_key=True, serialize=False)),
                ('message', models.TextField()),
                ('duration_ms', models.FloatField(blank=True, null=True)),
                ('correlation_id', models.CharField(blank=True, max_length=255)),
                ('timestamp', models.DateTimeField(auto_now_add=True)),
                ('server', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='persistence.servermodel')),
            ],
            options={'db_table': 'transaction_logs', 'ordering': ['-timestamp']},
        ),
        migrations.CreateModel(
            name='ProcessingLogModel',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, primary_key=True, serialize=False)),
                ('message', models.TextField()),
                ('level', models.CharField(default='INFO', max_length=20)),
                ('module', models.CharField(blank=True, max_length=255)),
                ('duration_ms', models.FloatField(blank=True, null=True)),
                ('timestamp', models.DateTimeField(auto_now_add=True)),
            ],
            options={'db_table': 'processing_logs', 'ordering': ['-timestamp']},
        ),
        migrations.CreateModel(
            name='ApplicationLogModel',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, primary_key=True, serialize=False)),
                ('message', models.TextField()),
                ('level', models.CharField(default='INFO', max_length=20)),
                ('module', models.CharField(blank=True, max_length=255)),
                ('timestamp', models.DateTimeField(auto_now_add=True)),
            ],
            options={'db_table': 'application_logs', 'ordering': ['-timestamp']},
        ),
        migrations.CreateModel(
            name='ExceptionLogModel',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, primary_key=True, serialize=False)),
                ('message', models.TextField()),
                ('exception_type', models.CharField(max_length=255)),
                ('traceback', models.TextField(blank=True)),
                ('module', models.CharField(blank=True, max_length=255)),
                ('timestamp', models.DateTimeField(auto_now_add=True)),
            ],
            options={'db_table': 'exception_logs', 'ordering': ['-timestamp']},
        ),
        migrations.CreateModel(
            name='TelemetryModel',
            fields=[
                ('id', models.BigAutoField(primary_key=True, serialize=False)),
                ('ts', models.DateTimeField(auto_now_add=True)),
                ('requests_per_min', models.FloatField(default=0)),
                ('avg_latency_ms', models.FloatField(default=0)),
                ('error_rate', models.FloatField(default=0)),
            ],
            options={'db_table': 'telemetry', 'ordering': ['-ts']},
        ),
    ]
