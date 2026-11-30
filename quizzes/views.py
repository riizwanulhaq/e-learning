from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from .models import Quiz
from .services import start_attempt, grade_attempt
def quiz_list(request):
    return render(request,"quizzes/list.html",{"quizzes":Quiz.objects.select_related("course").all()})
@login_required
def quiz_take(request,pk):
    quiz=get_object_or_404(Quiz,pk=pk)
    if request.method=="POST":
        attempt=start_attempt(request.user,quiz)
        answers={int(k.split("_")[1]):v for k,v in request.POST.items() if k.startswith("q_")}
        grade_attempt(attempt,answers)
        return redirect("quiz_result",attempt_id=attempt.id)
    return render(request,"quizzes/take.html",{"quiz":quiz,"questions":quiz.questions.prefetch_related("choices")})
@login_required
def quiz_result(request,attempt_id):
    from .models import Attempt
    attempt=get_object_or_404(Attempt,pk=attempt_id,student=request.user)
    return render(request,"quizzes/result.html",{"attempt":attempt})
