from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from app.models import Survey, Question, QuestionInSurvey, Answer, Organizations, Departments, Persons, \
    SurveyParticipant, ParticipantResponse
from django.db import transaction
from django.utils import timezone
from django.contrib import messages

from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from django.db import transaction
from django.contrib import messages
from django.utils import timezone
from django.http import JsonResponse
from app.models import (
    Organizations, Survey, QuestionInSurvey, Answer,
    Departments, Persons, SurveyParticipant, ParticipantResponse
)

class VoteView(View):
    def get(self, request, organization_slug):
        organization = get_object_or_404(
            Organizations, url_in_system__icontains=organization_slug
        )

        # 🔹 Faol so‘rovnomalar
        surveys = Survey.objects.filter(organization=organization, status=1)

        # 🔹 Savollarni olish
        questions_in_surveys = QuestionInSurvey.objects.filter(
            survey__in=surveys
        ).select_related('question')

        # 🔹 Javoblar lug‘ati
        answers_by_question = {}
        for qs in questions_in_surveys:
            answers = Answer.objects.filter(question=qs.question)
            answers_by_question[qs.question.id] = answers

        # 🔹 Bo‘limlar
        departments = Departments.objects.filter(organization=organization)
        print(departments)
        context = {
            'organization': organization,
            'departments': departments,
            'surveys': surveys,
            'questions_in_surveys': questions_in_surveys,
            'answers_by_question': answers_by_question,
        }
        return render(request, 'view_app/vote.html', context)

    @transaction.atomic
    def post(self, request, organization_slug):
        organization = get_object_or_404(
            Organizations, url_in_system__icontains=organization_slug
        )

        # 🔹 Bo‘lim va xodim tanlovi
        department_id = request.POST.get('department_id')
        person_id = request.POST.get('person_id')

        if not department_id or not person_id:
            messages.error(request, "Iltimos, bo‘lim va xodimni tanlang.")
            return redirect(request.path)

        department = get_object_or_404(
            Departments, id=department_id, organization=organization
        )
        person = get_object_or_404(Persons, id=person_id, departmentID=department)

        # 🔹 So‘rovnoma ma’lumotlari
        survey_id = request.POST.get('survey_id')
        fullname = request.POST.get('fullname')
        phone = request.POST.get('phone')
        email = request.POST.get('email')

        survey = get_object_or_404(Survey, id=survey_id, organization=organization)

        remote_address = request.META.get('REMOTE_ADDR')
        user_agent = request.META.get('HTTP_USER_AGENT', 'unknown')

        # 🔹 Ishtirokchini saqlash yoki olish
        participant, created = SurveyParticipant.objects.get_or_create(
            survey=survey,
            person=person,
            defaults={
                'department': department,
                'fullname': fullname,
                'phone': phone,
                'email': email,
                'remote_address': remote_address,
                'user_agent': user_agent,
                'inserted_time': timezone.now(),
            }
        )

        # 🔹 Savollarni saqlash
        for key, value in request.POST.items():
            if key.startswith('question_'):
                question_id = key.split('_')[1]
                question_in_survey = get_object_or_404(
                    QuestionInSurvey, question_id=question_id, survey=survey
                )
                question_type = question_in_survey.question.question_type

                if question_type == 3:
                    filled_answer = value.strip()
                    ParticipantResponse.objects.update_or_create(
                        participant=participant,
                        question_in_survey=question_in_survey,
                        defaults={'filled_answer': filled_answer, 'selected_answer': None},
                    )
                else:
                    # Bir nechta tanlovli (checkbox) variantlar
                    if isinstance(value, list):
                        for ans_id in value:
                            answer = get_object_or_404(Answer, id=ans_id)
                            ParticipantResponse.objects.update_or_create(
                                participant=participant,
                                question_in_survey=question_in_survey,
                                selected_answer=answer,
                            )
                    else:
                        # Bitta variantli (radio)
                        answer = get_object_or_404(Answer, id=value)
                        ParticipantResponse.objects.update_or_create(
                            participant=participant,
                            question_in_survey=question_in_survey,
                            defaults={'selected_answer': answer, 'filled_answer': ''},
                        )

        messages.success(request, "So‘rovnoma muvaffaqiyatli yuborildi! Rahmat ishtirokingiz uchun.")
        return redirect(request.path)  # 🔁 Shu sahifaga qaytish


class EmployeesByDepartmentView(View):
    def get(self, request):
        department_id = request.GET.get('department_id')
        if not department_id:
            return JsonResponse({'error': 'Department ID is required'}, status=400)

        employees = Persons.objects.filter(departmentID_id=department_id).values('id', 'fullname')
        return JsonResponse({'employees': list(employees)})


class OrganizationsAdminView(View):
    def get(self, request):
        return render(request, 'view_app/organizationsAdmin.html')