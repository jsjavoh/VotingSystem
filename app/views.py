from django.shortcuts import render
from django.views import View
from django.shortcuts import render, redirect
from django.views import View
from django.contrib import messages
from .forms import (RegionForm, DistrictForm, OrganizationForm, DepartmentsForm,
                    PersonsForm, QuestionForm, AnswerForm, SurveyForm, QuestionInSurveyForm,
                    SurveyParticipantForm, ParticipantResponseForm
                    )
class HomeView(View):
    def get(self, request):

        return render(request, 'app/home.html')


from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.views import View
from .forms import RegionForm


class RegionsView(View):
    def get(self, request):
        form = RegionForm()
        context = {'form': form}
        return render(request, 'app/region.html', context)

    def post(self, request):
        form = RegionForm(data=request.POST)
        if form.is_valid():
            form.save()
            return redirect('app:home')
        return render(request, 'app/region.html', {'form': form})


class DistrictsView(View):
    def get(self, request):
        form = DistrictForm()
        context = {
            'form':form,
        }
        return render(request, 'app/disrict.html', context)
    def post(self, request):
        form = DistrictForm(data=request.POST)
        context = {
            'form':form,
        }
        if form.is_valid():
            form.save()
            return redirect('app:home')
        return render(request, 'app/disrict.html', context)


class OrganizationView(View):
    def get(self, request):
        form = OrganizationForm()
        context = {
            'form':form,
        }
        return render(request, 'app/disrict.html', context)
    def post(self, request):
        form = OrganizationForm(data=request.POST)
        context = {
            'form':form,
        }
        if form.is_valid():
            form.save()
            return redirect('app:home')
        return render(request, 'app/disrict.html', context)

class DepartmentView(View):
    def get(self, request):
        form = DepartmentsForm()
        context = {
            'form':form,
        }
        return render(request, 'app/department.html', context)
    def post(self, request):
        form = DepartmentsForm(data=request.POST)
        context = {
            'form':form,
        }
        if form.is_valid():
            form.save()
            return redirect('app:home')
        return render(request, 'app/department.html', context)

class QuestionInSurveyView(View):
    def get(self, request):
        form = QuestionInSurveyForm()
        context = {
            'form':form,
        }
        return render(request, 'app/questionInSurvey.html', context)
    def post(self, request):
        form = QuestionInSurveyForm(data=request.POST)
        context = {
            'form':form,
        }
        if form.is_valid():
            form.save()
            return redirect('app:home')
        return render(request, 'app/questionInSurvey.html', context)


class PersonView(View):
    def get(self, request):
        form = PersonsForm()
        context = {
            'form':form,
        }
        return render(request, 'app/person.html', context)
    def post(self, request):
        form = PersonsForm(data=request.POST)
        context = {
            'form':form,
        }
        if form.is_valid():
            form.save()
            return redirect('app:home')
        return render(request, 'app/person.html', context)

class QuestionView(View):
    def get(self, request):
        form = QuestionForm()
        context = {
            'form':form,
        }
        return render(request, 'app/question.html', context)
    def post(self, request):
        form = QuestionForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('app:home')
        context = {
            'form':form,
        }
        return render(request, 'app/question.html', context)

class AnswerView(View):
    def get(self, request):
        form = AnswerForm()
        context = {
            'form':form,
        }
        return render(request, 'app/answer.html', context)
    def post(self, request):
        form = AnswerForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('app:home')
        context = {
            'form':form,
        }
        return render(request, 'app/answer.html', context)

class SurveyView(View):
    def get(self, request):
        form = SurveyForm()
        context = {
            'form':form,
        }
        return render(request, 'app/survey.html', context)
    def post(self, request):
        form = SurveyForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('app:home')
        context = {
            'form':form,
        }
        return render(request, 'app/survey.html', context)

class SurveyParticipantView(View):
    def get(self, request):
        form = SurveyParticipantForm()
        context = {
            'form':form,
        }
        return render(request, 'app/surveyParticipant.html', context)
    def post(self, request):
        form = SurveyParticipantForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('app:home')
        context = {
            'form':form,
        }
        return render(request, 'app/surveyParticipant.html', context)

class ParticipantResponseView(View):
    def get(self, request):
        form = ParticipantResponseForm()
        context = {
            'form':form,
        }
        return render(request, 'app/participantResponseForm.html', context)
    def post(self, request):
        form = ParticipantResponseForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('app:home')
        context = {
            'form':form,
        }
        return render(request, 'app/participantResponseForm.html', context)

