from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .services.aggregation import student_summary, cohort_stats, topic_leaderboard_data
from adaptive.services.recommender import study_plan, recommend_topic_focus
from adaptive.services.risk import predict_risk
@login_required
def dashboard(request):
    summary=student_summary(request.user)
    return render(request,"analytics/dashboard.html",{"summary":summary,"plan":study_plan(request.user),"focus":recommend_topic_focus(request.user),"risk":predict_risk(request.user),"topics":topic_leaderboard_data(),"cohort":cohort_stats()})
