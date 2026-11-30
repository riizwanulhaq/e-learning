from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from courses.models import Category, Course, Lesson
from courses.services import enroll_student
from quizzes.models import Quiz, Question, Choice
from quizzes.services import start_attempt, grade_attempt
from adaptive.services.mastery import update_mastery, estimate_mastery
from adaptive.services.recommender import recommend_next_lessons, recommended_difficulty
from adaptive.services.risk import logistic_risk, predict_risk
from adaptive.services.knowledge_tracing import KnowledgeTracer
from assignments.models import Assignment
from assignments.services import submit_assignment, grade_submission
User=get_user_model()
def make_course():
    cat=Category.objects.create(name="Programming")
    teacher=User.objects.create_user(username="rizwan",first_name="Rizwan")
    student=User.objects.create_user(username="musa",first_name="Musa")
    course=Course.objects.create(title="Python Programming",category=cat,instructor=teacher,description="Python course")
    lesson=Lesson.objects.create(course=course,title="Functions",topic="Functions",content="...",order=1,difficulty=0.4)
    return cat,teacher,student,course,lesson
class ModelTests(TestCase):
    def test_course_and_lesson_creation(self):
        _,_,_,course,lesson=make_course()
        self.assertEqual(course.lesson_count,1); self.assertEqual(lesson.topic,"Functions"); self.assertTrue(course.slug)
    def test_enrollment_and_progress(self):
        _,_,student,course,lesson=make_course()
        enroll,_=enroll_student(student,course); self.assertEqual(enroll.progress_percent(),0.0)
        from courses.services import mark_lesson_complete
        mark_lesson_complete(student,lesson); self.assertEqual(enroll.progress_percent(),100.0)
class QuizTests(TestCase):
    def test_quiz_auto_grading(self):
        _,_,student,course,lesson=make_course()
        quiz=Quiz.objects.create(course=course,lesson=lesson,title="Functions Quiz",topic="Functions")
        q=Question.objects.create(quiz=quiz,text="2+2?",points=1)
        good=Choice.objects.create(question=q,text="4",is_correct=True); Choice.objects.create(question=q,text="5")
        attempt=start_attempt(student,quiz); percent=grade_attempt(attempt,{q.id:good.id})
        self.assertEqual(percent,100.0); attempt.refresh_from_db(); self.assertTrue(attempt.passed)
class AdaptiveTests(TestCase):
    def test_mastery_update_increases(self):
        _,_,student,_,_=make_course()
        self.assertEqual(estimate_mastery(0.0,1.0,0),1.0)
        rec=update_mastery(student,"Functions",0.9); self.assertGreater(rec.mastery,0.5); self.assertEqual(rec.attempts,1)
    def test_recommendation(self):
        _,_,student,course,lesson=make_course()
        self.assertAlmostEqual(recommended_difficulty(0.5),0.62,places=2)
        recs=recommend_next_lessons(student); self.assertIn(lesson,recs)
    def test_risk_logistic_and_predict(self):
        _,_,student,_,_=make_course()
        low=logistic_risk({"avg_score":0.1,"mean_mastery":0.1,"completion_rate":0.0,"recent_trend":-0.2})
        high=logistic_risk({"avg_score":0.95,"mean_mastery":0.9,"completion_rate":1.0,"recent_trend":0.2})
        self.assertGreater(low,high); result=predict_risk(student); self.assertIn("risk_score",result)
    def test_knowledge_tracing(self):
        tracer=KnowledgeTracer(); tracer.trace([True,True,True]); self.assertGreater(tracer.p_know,0.25)
class AssignmentTests(TestCase):
    def test_assignment_grading_updates_mastery(self):
        _,_,student,course,lesson=make_course()
        a=Assignment.objects.create(course=course,lesson=lesson,title="Work",topic="Functions",instructions="Do it",max_score=100)
        sub=submit_assignment(student,a,"answer"); grade_submission(sub,80)
        sub.refresh_from_db(); self.assertEqual(sub.percent,80.0)
        from adaptive.models import TopicMastery
        self.assertTrue(TopicMastery.objects.filter(student=student,topic="Functions").exists())
class PageTests(TestCase):
    def test_home_and_courses_pages(self):
        make_course(); c=Client()
        self.assertEqual(c.get("/").status_code,200); self.assertEqual(c.get("/courses/").status_code,200); self.assertEqual(c.get("/accounts/login/").status_code,200)
