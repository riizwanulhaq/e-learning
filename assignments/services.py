from django.utils import timezone
from .models import Submission
def submit_assignment(student,assignment,content):
    sub,_=Submission.objects.update_or_create(assignment=assignment,student=student,defaults={"content":content,"score":None,"feedback":"","graded_at":None})
    return sub
def grade_submission(submission,score,feedback=""):
    max_score=submission.assignment.max_score
    submission.score=max(0.0,min(float(score),max_score)); submission.feedback=feedback; submission.graded_at=timezone.now(); submission.save()
    # Update mastery from graded work
    try:
        from adaptive.services.mastery import update_mastery
        update_mastery(submission.student, submission.assignment.topic, submission.percent/100.0)
    except Exception:
        pass
    return submission
def average_score_for_student(student):
    subs=Submission.objects.filter(student=student,score__isnull=False)
    percents=[s.percent for s in subs if s.percent is not None]
    return round(sum(percents)/len(percents),2) if percents else 0.0
