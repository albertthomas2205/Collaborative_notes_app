from django.db import models
from django.contrib.auth.models import User

class Note(models.Model):
    title = models.CharField(max_length=255)
    content = models.TextField(blank=True, default='')
    owner = models.ForeignKey(User, related_name='notes', on_delete=models.CASCADE)
    collaborators = models.ManyToManyField(User, related_name='shared_notes', blank=True)
    last_updated = models.DateTimeField(auto_now=True)
    version = models.IntegerField(default=0)
    def __str__(self):
        return self.title

class NoteVersion(models.Model):
    note = models.ForeignKey(Note, related_name='versions', on_delete=models.CASCADE)
    content = models.TextField()
    updated_by = models.ForeignKey(User, on_delete=models.CASCADE)
    updated_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ['-updated_at']
