from django.contrib import admin
from .models import (Regions, Districts, AccessLogs, BlackList, Organizations,
                     Users, Departments, Persons, Question, Answer, Survey,
                     QuestionInSurvey, SurveyParticipant, ParticipantResponse)

admin.site.register(Regions)
admin.site.register(Districts)
admin.site.register(AccessLogs)
admin.site.register(BlackList)
admin.site.register(Organizations)
admin.site.register(Users)
admin.site.register(Departments)
admin.site.register(Persons)
admin.site.register(Question)
admin.site.register(Answer)
admin.site.register(Survey)
admin.site.register(QuestionInSurvey)
admin.site.register(SurveyParticipant)
admin.site.register(ParticipantResponse)
