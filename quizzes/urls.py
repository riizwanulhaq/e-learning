from django.urls import path
from . import views
urlpatterns=[path("",views.quiz_list,name="quiz_list"),path("<int:pk>/take/",views.quiz_take,name="quiz_take"),path("attempts/<int:attempt_id>/",views.quiz_result,name="quiz_result")]
