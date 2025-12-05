from django.db import models
import uuid
# Create your models here.


class Chat(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    messages = models.JSONField(default=list)
    title = models.CharField(max_length=255, default="New Chat")

    def __str__(self):
        return self.title
