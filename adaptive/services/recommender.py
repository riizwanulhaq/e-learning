"""Difficulty recommendation for the next lesson."""
from .mastery import mastery_by_topic, weakest_topics
def recommended_difficulty(mastery):
    mastery=max(0.0,min(1.0,float(mastery)))
    # Target the zone just above current mastery: challenging but reachable.
    return round(min(0.95, max(0.15, mastery+0.12)),3)
def recommend_next_lessons(student, limit=5):
    from courses.models import Lesson, LessonCompletion
    completed=set(LessonCompletion.objects.filter(student=student).values_list("lesson_id",flat=True))
    masteries=mastery_by_topic(student)
    candidates=[]
    for lesson in Lesson.objects.select_related("course").all():
        if lesson.id in completed: continue
        mastery=masteries.get(lesson.topic,0.25)
        target=recommended_difficulty(mastery)
        distance=abs(lesson.difficulty-target)
        # Prefer weak topics and lessons close to the target difficulty.
        priority=(1.0-mastery)*0.6 + (1.0-distance)*0.4
        candidates.append((round(priority,4), lesson))
    candidates.sort(key=lambda x: (-x[0], x[1].course_id, x[1].order))
    return [lesson for _,lesson in candidates[:limit]]
def recommend_topic_focus(student):
    weak=weakest_topics(student,limit=3)
    return [{"topic":m.topic,"mastery":m.mastery,"action":"review and practise"} if m.mastery<0.6 else {"topic":m.topic,"mastery":m.mastery,"action":"advance to harder material"} for m in weak]
def study_plan(student):
    lessons=recommend_next_lessons(student,limit=5)
    return [{"lesson":l.title,"course":l.course.title,"topic":l.topic,"difficulty":l.difficulty,"minutes":l.estimated_minutes} for l in lessons]
