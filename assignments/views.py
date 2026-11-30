from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from .models import Assignment
from .services import submit_assignment
def assignment_list(request):
    return render(request,"assignments/list.html",{"assignments":Assignment.objects.select_related("course").all()})
@login_required
def assignment_detail(request,pk):
    assignment=get_object_or_404(Assignment,pk=pk)
    if request.method=="POST":
        submit_assignment(request.user,assignment,request.POST.get("content",""))
        return redirect("assignment_detail",pk=pk)
    return render(request,"assignments/detail.html",{"assignment":assignment})
