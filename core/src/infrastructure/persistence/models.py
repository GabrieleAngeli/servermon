from django.db import models
import uuid


class ServerModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    name = models.CharField(max_length=255)
    host = models.CharField(max_length=255)
    port = models.IntegerField(default=22)
    environment = models.CharField(max_length=50, default='production')
    status = models.CharField(max_length=50, default='unknown')
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = 'persistence'
        db_table = 'servers'
        managed = False
