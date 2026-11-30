from django.conf import settings
from django.db import models
from courses.models import Course, Lesson
class Assignment(models.Model):
    course=models.ForeignKey(Course,on_delete=models.CASCADE,related_name="assignments")
    lesson=models.ForeignKey(Lesson,on_delete=models.SET_NULL,null=True,blank=True,related_name="assignments")
    title=models.CharField(max_length=200)
    topic=models.CharField(max_length=120,db_index=True)
    instructions=models.TextField()
    max_score=models.FloatField(default=100.0)
    due_date=models.DateTimeField(null=True,blank=True)
    created_at=models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.title
class Submission(models.Model):
    assignment=models.ForeignKey(Assignment,on_delete=models.CASCADE,related_name="submissions")
    student=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name="submissions")
    content=models.TextField()
    submitted_at=models.DateTimeField(auto_now_add=True)
    score=models.FloatField(null=True,blank=True)
    feedback=models.TextField(blank=True)
    graded_at=models.DateTimeField(null=True,blank=True)
    class Meta: unique_together=[("assignment","student")]
    @property
    def percent(self):
        if self.score is None or not self.assignment.max_score: return None
        return round(self.score*100.0/self.assignment.max_score,2)
    def __str__(self): return f"{self.student} - {self.assignment}"
