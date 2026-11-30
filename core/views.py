from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from courses.services import published_courses
def home(request):
    return render(request,"core/home.html",{"courses":published_courses()[:6]})
@login_required
def dashboard(request):
    return redirect("analytics_dashboard")
