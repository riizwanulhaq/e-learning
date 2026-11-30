from django.contrib import admin
from .models import Quiz, Question, Choice, Attempt
admin.site.register([Quiz, Question, Choice, Attempt])
