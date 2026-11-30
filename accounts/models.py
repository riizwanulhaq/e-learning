from django.conf import settings
from django.db import models
class Profile(models.Model):
    ROLE_CHOICES=[("student","Student"),("instructor","Instructor")]
    user=models.OneToOneField(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name="profile")
    role=models.CharField(max_length=20,choices=ROLE_CHOICES,default="student")
    bio=models.TextField(blank=True)
    learning_goal=models.CharField(max_length=200,blank=True)
    created_at=models.DateTimeField(auto_now_add=True)
    def __str__(self): return f"{self.user.username} ({self.role})"
    @property
    def display_name(self): return self.user.first_name or self.user.username
