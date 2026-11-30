from django.conf import settings
from django.db import models
from django.utils.text import slugify
class Category(models.Model):
    name=models.CharField(max_length=120,unique=True)
    slug=models.SlugField(max_length=140,unique=True,blank=True)
    description=models.TextField(blank=True)
    def save(self,*a,**k):
        if not self.slug: self.slug=slugify(self.name)
        super().save(*a,**k)
    def __str__(self): return self.name
class Course(models.Model):
    LEVEL_CHOICES=[("beginner","Beginner"),("intermediate","Intermediate"),("advanced","Advanced")]
    title=models.CharField(max_length=200)
    slug=models.SlugField(max_length=220,unique=True,blank=True)
    category=models.ForeignKey(Category,on_delete=models.CASCADE,related_name="courses")
    instructor=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.SET_NULL,null=True,related_name="taught_courses")
    description=models.TextField()
    level=models.CharField(max_length=20,choices=LEVEL_CHOICES,default="beginner")
    is_published=models.BooleanField(default=True)
    created_at=models.DateTimeField(auto_now_add=True)
    def save(self,*a,**k):
        if not self.slug: self.slug=slugify(self.title)
        super().save(*a,**k)
    def __str__(self): return self.title
    @property
    def lesson_count(self): return self.lessons.count()
class Lesson(models.Model):
    course=models.ForeignKey(Course,on_delete=models.CASCADE,related_name="lessons")
    title=models.CharField(max_length=200)
    topic=models.CharField(max_length=120,db_index=True)
    content=models.TextField()
    order=models.PositiveIntegerField(default=1)
    difficulty=models.FloatField(default=0.5,help_text="0.0 to 1.0")
    estimated_minutes=models.PositiveIntegerField(default=30)
    class Meta: ordering=["order"]; unique_together=[("course","order")]
    def __str__(self): return f"{self.course.title}: {self.title}"
class Enrollment(models.Model):
    student=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name="enrollments")
    course=models.ForeignKey(Course,on_delete=models.CASCADE,related_name="enrollments")
    enrolled_at=models.DateTimeField(auto_now_add=True)
    completed_at=models.DateTimeField(null=True,blank=True)
    class Meta: unique_together=[("student","course")]
    def __str__(self): return f"{self.student} in {self.course}"
    def progress_percent(self):
        total=self.course.lessons.count()
        if total==0: return 0.0
        done=LessonCompletion.objects.filter(student=self.student,lesson__course=self.course).count()
        return round(done*100.0/total,1)
class LessonCompletion(models.Model):
    student=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name="completions")
    lesson=models.ForeignKey(Lesson,on_delete=models.CASCADE,related_name="completions")
    completed_at=models.DateTimeField(auto_now_add=True)
    class Meta: unique_together=[("student","lesson")]
