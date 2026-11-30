from django.contrib import admin
from .models import Assignment, Submission
admin.site.register([Assignment, Submission])
