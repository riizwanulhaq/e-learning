from django.conf import settings
from django.db import models
from courses.models import Course, Lesson
class Quiz(models.Model):
    course=models.ForeignKey(Course,on_delete=models.CASCADE,related_name="quizzes")
    lesson=models.ForeignKey(Lesson,on_delete=models.SET_NULL,null=True,blank=True,related_name="quizzes")
    title=models.CharField(max_length=200)
    topic=models.CharField(max_length=120,db_index=True)
    description=models.TextField(blank=True)
    pass_percent=models.FloatField(default=60.0)
    def __str__(self): return self.title
    @property
    def question_count(self): return self.questions.count()
class Question(models.Model):
    quiz=models.ForeignKey(Quiz,on_delete=models.CASCADE,related_name="questions")
    text=models.TextField()
    points=models.FloatField(default=1.0)
    order=models.PositiveIntegerField(default=1)
    class Meta: ordering=["order"]
    def __str__(self): return self.text[:60]
class Choice(models.Model):
    question=models.ForeignKey(Question,on_delete=models.CASCADE,related_name="choices")
    text=models.CharField(max_length=300)
    is_correct=models.BooleanField(default=False)
    def __str__(self): return self.text
class Attempt(models.Model):
    quiz=models.ForeignKey(Quiz,on_delete=models.CASCADE,related_name="attempts")
    student=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name="quiz_attempts")
    started_at=models.DateTimeField(auto_now_add=True)
    submitted_at=models.DateTimeField(null=True,blank=True)
    score_percent=models.FloatField(null=True,blank=True)
    passed=models.BooleanField(default=False)
    def __str__(self): return f"{self.student} - {self.quiz} - {self.score_percent}"
class Answer(models.Model):
    attempt=models.ForeignKey(Attempt,on_delete=models.CASCADE,related_name="answers")
    question=models.ForeignKey(Question,on_delete=models.CASCADE)
    selected_choice=models.ForeignKey(Choice,on_delete=models.SET_NULL,null=True,blank=True)
    is_correct=models.BooleanField(default=False)
    class Meta: unique_together=[("attempt","question")]
