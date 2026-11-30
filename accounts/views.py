from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import render, redirect
from django.views import View
from .models import Profile
class RegisterView(View):
    def get(self,request): return render(request,"accounts/register.html",{"form":UserCreationForm()})
    def post(self,request):
        form=UserCreationForm(request.POST)
        if form.is_valid():
            user=form.save(); Profile.objects.get_or_create(user=user); login(request,user); return redirect("dashboard")
        return render(request,"accounts/register.html",{"form":form})
