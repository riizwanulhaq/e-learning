"""Aggregation helpers for dashboards and cohort reporting."""
from django.db.models import Avg, Count
def student_summary(student):
    from courses.models import Enrollment, LessonCompletion
    from quizzes.models import Attempt
    from assignments.models import Submission
    from adaptive.models import TopicMastery
    enrollments=Enrollment.objects.filter(student=student)
    progress=[e.progress_percent() for e in enrollments]
    quiz_scores=list(Attempt.objects.filter(student=student,score_percent__isnull=False).values_list("score_percent",flat=True))
    assignment_percents=[s.percent for s in Submission.objects.filter(student=student,score__isnull=False) if s.percent is not None]
    masteries=list(TopicMastery.objects.filter(student=student).values_list("mastery",flat=True))
    return {
        "courses_enrolled": enrollments.count(),
        "lessons_completed": LessonCompletion.objects.filter(student=student).count(),
        "average_progress": round(sum(progress)/len(progress),2) if progress else 0.0,
        "average_quiz_score": round(sum(quiz_scores)/len(quiz_scores),2) if quiz_scores else 0.0,
        "average_assignment_score": round(sum(assignment_percents)/len(assignment_percents),2) if assignment_percents else 0.0,
        "mean_mastery": round(sum(masteries)/len(masteries),4) if masteries else 0.0,
        "quiz_attempts": len(quiz_scores),
    }
def cohort_stats():
    from courses.models import Course, Enrollment
    from quizzes.models import Attempt
    per_course=[]
    for course in Course.objects.all():
        attempts=Attempt.objects.filter(quiz__course=course,score_percent__isnull=False)
        per_course.append({"course":course.title,"enrollments":Enrollment.objects.filter(course=course).count(),"average_quiz_score":round(attempts.aggregate(v=Avg("score_percent"))["v"] or 0,2),"attempts":attempts.count()})
    return {"courses":per_course,"total_enrollments":Enrollment.objects.count()}
def topic_leaderboard_data():
    from adaptive.models import TopicMastery
    rows=TopicMastery.objects.values("topic").annotate(avg_mastery=Avg("mastery"),learners=Count("student",distinct=True)).order_by("-avg_mastery")
    return [{"topic":r["topic"],"avg_mastery":round(r["avg_mastery"] or 0,4),"learners":r["learners"]} for r in rows]
