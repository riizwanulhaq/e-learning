from django.utils import timezone
from .models import Attempt, Answer
def grade_attempt(attempt, answers):
    """answers: dict question_id -> choice_id. Auto-grades and returns percent."""
    total=0.0; earned=0.0
    for question in attempt.quiz.questions.prefetch_related("choices").all():
        total+=question.points
        choice_id=answers.get(question.id) or answers.get(str(question.id))
        selected=None; correct=False
        if choice_id:
            selected=question.choices.filter(id=int(choice_id)).first()
            correct=bool(selected and selected.is_correct)
        if correct: earned+=question.points
        Answer.objects.update_or_create(attempt=attempt,question=question,defaults={"selected_choice":selected,"is_correct":correct})
    percent=round(earned*100.0/total,2) if total else 0.0
    attempt.score_percent=percent; attempt.passed=percent>=attempt.quiz.pass_percent; attempt.submitted_at=timezone.now(); attempt.save()
    try:
        from adaptive.services.mastery import update_mastery
        update_mastery(attempt.student, attempt.quiz.topic, percent/100.0)
    except Exception:
        pass
    return percent
def start_attempt(student,quiz):
    return Attempt.objects.create(student=student,quiz=quiz)
def best_score(student,quiz):
    scores=Attempt.objects.filter(student=student,quiz=quiz,score_percent__isnull=False).values_list("score_percent",flat=True)
    return max(scores) if scores else None
