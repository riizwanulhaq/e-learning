from django.utils import timezone
from .models import Enrollment, LessonCompletion, Course
def enroll_student(student,course):
    enrollment,created=Enrollment.objects.get_or_create(student=student,course=course)
    return enrollment,created
def mark_lesson_complete(student,lesson):
    completion,created=LessonCompletion.objects.get_or_create(student=student,lesson=lesson)
    enrollment,_=Enrollment.objects.get_or_create(student=student,course=lesson.course)
    if enrollment.progress_percent()>=100 and not enrollment.completed_at:
        enrollment.completed_at=timezone.now(); enrollment.save(update_fields=["completed_at"])
    return completion
def course_progress(student,course):
    enrollment=Enrollment.objects.filter(student=student,course=course).first()
    return enrollment.progress_percent() if enrollment else 0.0
def published_courses():
    return Course.objects.filter(is_published=True).select_related("category","instructor").prefetch_related("lessons")
