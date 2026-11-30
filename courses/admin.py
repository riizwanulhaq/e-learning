from django.contrib import admin
from .models import Category, Course, Lesson, Enrollment
admin.site.register([Category, Course, Lesson, Enrollment])
