from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from django.db import transaction
from django.contrib import messages
from django.utils import timezone
from django.http import JsonResponse
from django.utils.html import strip_tags  # XSS himoyasi uchun qo'shildi
from app.models import (
    Organizations, Survey, QuestionInSurvey, Answer,
    Departments, Persons, SurveyParticipant, ParticipantResponse
)
from .forms import VoteForm
import re


class VoteView(View):
    def get(self, request, organization_slug):
        organization = get_object_or_404(
            Organizations, url_in_system__icontains=organization_slug
        )

        # Aktiv so‘rovnomalar va savollar
        surveys = Survey.objects.filter(organization=organization, status=1)
        questions_in_surveys = QuestionInSurvey.objects.filter(
            survey__in=surveys
        ).select_related('question')

        # Savolga tegishli javob variantlari
        answers_by_question = {
            qs.question.id: Answer.objects.filter(question=qs.question, status=1)
            for qs in questions_in_surveys
        }

        form = VoteForm(organization=organization)

        context = {
            'organization': organization,
            'surveys': surveys,
            'questions_in_surveys': questions_in_surveys,
            'answers_by_question': answers_by_question,
            'form': form,
        }
        return render(request, 'view_app/vote.html', context)

    @transaction.atomic
    def post(self, request, organization_slug):
        organization = get_object_or_404(
            Organizations, url_in_system__icontains=organization_slug
        )
        form = VoteForm(request.POST, organization=organization)

        surveys = Survey.objects.filter(organization=organization, status=1)
        questions_in_surveys = QuestionInSurvey.objects.filter(
            survey__in=surveys
        ).select_related('question')

        answers_by_question = {
            qs.question.id: Answer.objects.filter(question=qs.question, status=1)
            for qs in questions_in_surveys
        }

        if not form.is_valid():
            messages.error(request, "Ma’lumotlarni to‘liq va to‘g‘ri kiriting.")
            return render(request, 'view_app/vote.html', {
                'organization': organization,
                'surveys': surveys,
                'questions_in_surveys': questions_in_surveys,
                'answers_by_question': answers_by_question,
                'form': form,
            })

        department = form.cleaned_data['department_id']
        person = form.cleaned_data['person_id']
        fullname = form.cleaned_data.get('fullname', '').strip()
        phone = form.cleaned_data.get('phone', '').strip()
        email = form.cleaned_data.get('email', '').strip()

        survey_ids = request.POST.getlist('survey_id')
        if not survey_ids:
            messages.error(request, "Hech qanday so'rovnoma tanlanmagan.")
            return redirect(request.path)

        saved_count = 0
        for survey_id in survey_ids:
            survey = get_object_or_404(Survey, id=survey_id, organization=organization, status=1)

            participant, created = SurveyParticipant.objects.get_or_create(
                survey=survey,
                person=person,
                defaults={
                    'department': department,
                    'fullname': fullname or '',
                    'phone': phone or '',
                    'email': email or '',
                    'remote_address': request.META.get('REMOTE_ADDR'),
                    'user_agent': request.META.get('HTTP_USER_AGENT', 'unknown'),
                }
            )

            # Agar allaqachon mavjud bo‘lsa, yangilaymiz
            if not created:
                participant.department = department
                participant.fullname = fullname or participant.fullname
                participant.phone = phone or participant.phone
                participant.email = email or participant.email
                participant.remote_address = participant.remote_address or request.META.get('REMOTE_ADDR')
                participant.user_agent = participant.user_agent or request.META.get('HTTP_USER_AGENT', 'unknown')
                participant.save()

            # Savollarni qayta ishlash
            survey_questions = [qs for qs in questions_in_surveys if qs.survey.id == survey.id]
            processed_questions = set()

            for qs in survey_questions:
                qid = str(qs.question.id)
                if qid in processed_questions:
                    continue
                processed_questions.add(qid)

                question = qs.question
                question_type = question.question_type
                selected_ids = request.POST.getlist(f'question_{qid}')

                response, _ = ParticipantResponse.objects.update_or_create(
                    participant=participant,
                    question_in_survey=qs,
                    defaults={'filled_answer': '', 'selected_answer': None}
                )
                response.selected_answers.clear()

                if question_type == 3:  # Matnli javob
                    response.filled_answer = strip_tags(request.POST.get(f'question_{qid}', '').strip())
                    response.save()
                elif question_type == 1:  # Radio
                    if selected_ids:
                        ans = get_object_or_404(Answer, id=selected_ids[0])
                        response.selected_answers.add(ans)
                        response.selected_answer = ans
                        response.save()
                elif question_type == 2:  # Checkbox
                    for aid in selected_ids:
                        ans = get_object_or_404(Answer, id=aid)
                        response.selected_answers.add(ans)
                    if selected_ids:
                        response.save()

                saved_count += 1

        if saved_count > 0:
            messages.success(request, f"So‘rovnoma muvaffaqiyatli yuborildi! {saved_count} ta javob saqlandi.")
        else:
            messages.error(request, "Hech qanday javob saqlanmadi. Qayta urinib ko‘ring.")

        return redirect(request.path)


class EmployeesByDepartmentView(View):
    def get(self, request):
        department_id = request.GET.get('department_id')
        if not department_id:
            return JsonResponse({'error': 'Department ID is required'}, status=400)

        employees = Persons.objects.filter(
            departmentID_id=department_id
        ).values('id', 'fullname')
        return JsonResponse({'employees': list(employees)})


class OrganizationsAdminView(View):
    def get(self, request):
        return render(request, 'view_app/organizationsAdmin.html')