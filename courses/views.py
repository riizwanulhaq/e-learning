from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from .models import Course
from .services import enroll_student, mark_lesson_complete, published_courses
def course_list(request):
    q=request.GET.get("q","")
    courses=published_courses()
    if q: courses=courses.filter(title__icontains=q)
    return render(request,"courses/list.html",{"courses":courses,"q":q})
def course_detail(request,slug):
    course=get_object_or_404(Course,slug=slug,is_published=True)
    return render(request,"courses/detail.html",{"course":course,"lessons":course.lessons.all()})
@login_required
def enroll(request,slug):
    course=get_object_or_404(Course,slug=slug)
    enroll_student(request.user,course)
    return redirect("course_detail",slug=slug)
@login_required
def complete_lesson(request,lesson_id):
    from .models import Lesson
    lesson=get_object_or_404(Lesson,id=lesson_id)
    mark_lesson_complete(request.user,lesson)
    return redirect("course_detail",slug=lesson.course.slug)
