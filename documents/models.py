from django.db import models
from pgvector.django import VectorField   
# Create your models here.
from django.conf import settings
from django.db import models

class Document(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    title = models.CharField(max_length=255)
    file = models.FileField(upload_to="pdfs/")
    created_at = models.DateTimeField(auto_now_add=True)

class Page(models.Model):
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name="pages")
    number = models.PositiveIntegerField()
    text = models.TextField()

from pgvector.django import VectorField   # mela

class Chunk(models.Model):
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name="chunks")
    page_number = models.PositiveIntegerField()
    text = models.TextField()
    embedding = VectorField(dimensions=384)