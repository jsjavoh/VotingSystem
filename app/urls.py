from django.urls import path
from .views import (HomeView, RegionsView, DistrictsView, OrganizationView, DepartmentView,
                    PersonView, QuestionView, AnswerView, SurveyView, QuestionInSurveyView,
                    SurveyParticipantView, ParticipantResponseView)

app_name = 'app'
urlpatterns = [
    path('', HomeView.as_view(), name='home'),
    path('region/', RegionsView.as_view(), name='region'),
    path('district/', DistrictsView.as_view(), name='district'),
    path('organization/', OrganizationView.as_view(), name='organization'),
    path('department/', DepartmentView.as_view(), name='department'),
    path('person/', PersonView.as_view(), name='person'),
    path('question/', QuestionView.as_view(), name='question'),
    path('answer/', AnswerView.as_view(), name='answer'),
    path('survey/', SurveyView.as_view(), name='survey'),
    path('questionInSurvey/', QuestionInSurveyView.as_view(), name='questionInSurvey'),
    path('surveyParticipant/', SurveyParticipantView.as_view(), name='surveyParticipant'),
    path('participantResponse/', ParticipantResponseView.as_view(), name='participantResponse'),

]