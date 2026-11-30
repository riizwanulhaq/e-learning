from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from accounts.models import Profile
from courses.models import Category, Course, Lesson
from assignments.models import Assignment
from quizzes.models import Quiz, Question, Choice
COURSES=[
 ("Python Programming","Programming","beginner",["Variables and Types","Functions","Object-Oriented Programming"]),
 ("Data Structures and Algorithms","Programming","intermediate",["Arrays and Linked Lists","Trees and Graphs","Sorting and Searching"]),
 ("Database Systems","Databases","intermediate",["Relational Model","SQL Queries","Transactions"]),
 ("Machine Learning Fundamentals","Data","intermediate",["Regression","Classification","Model Evaluation"]),
 ("Deep Learning with Neural Networks","Data","advanced",["Perceptrons and MLPs","Convolutional Networks","Training and Regularisation"]),
 ("Computer Vision","Data","advanced",["Image Processing","Feature Detection","Object Detection"]),
]
NAMES=[("Rizwan","instructor"),("Musa","student"),("Ahmed","student"),("Khan","student")]
class Command(BaseCommand):
    help="Seed courses, lessons, assignments and quizzes with course content."
    def handle(self,*args,**options):
        User=get_user_model(); users={}
        for name,role in NAMES:
            user,created=User.objects.get_or_create(username=name.lower(),defaults={"first_name":name})
            if created: user.set_password("demo-password-123"); user.save()
            Profile.objects.get_or_create(user=user,defaults={"role":role}); users[name]=user
        instructor=users["Rizwan"]
        for title,cat_name,level,topics in COURSES:
            cat,_=Category.objects.get_or_create(name=cat_name,defaults={"description":f"Courses in {cat_name}"})
            course,_=Course.objects.get_or_create(title=title,defaults={"category":cat,"instructor":instructor,"description":f"{title} covers core concepts, worked examples and assessed practice.","level":level})
            for idx,topic in enumerate(topics, start=1):
                lesson,_=Lesson.objects.get_or_create(course=course,order=idx,defaults={"title":topic,"topic":topic,"content":f"Lesson material for {topic} in {title}.","difficulty":round(0.3+idx*0.15,2),"estimated_minutes":35})
                Assignment.objects.get_or_create(course=course,title=f"{topic} Assignment",defaults={"lesson":lesson,"topic":topic,"instructions":f"Complete the exercises for {topic} and submit your work.","max_score":100})
                quiz,_=Quiz.objects.get_or_create(course=course,title=f"{topic} Quiz",defaults={"lesson":lesson,"topic":topic,"description":f"Check understanding of {topic}."})
                if not quiz.questions.exists():
                    q=Question.objects.create(quiz=quiz,text=f"Which statement best describes {topic}?",points=1,order=1)
                    Choice.objects.create(question=q,text=f"A core concept in {topic}",is_correct=True)
                    Choice.objects.create(question=q,text="An unrelated topic",is_correct=False)
                    Choice.objects.create(question=q,text="A formatting rule only",is_correct=False)
        self.stdout.write(self.style.SUCCESS("Seed complete: 6 courses created."))
