from django import forms
from .models import (Regions, Districts, Organizations, Departments, Persons,
                     Question, Answer, Survey, QuestionInSurvey, SurveyParticipant,
                     ParticipantResponse)


class RegionForm(forms.ModelForm):
    class Meta:
        model = Regions
        fields = ['name']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
        }

class DistrictForm(forms.ModelForm):
    class Meta:
        model = Districts
        fields = ['name', 'region']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'region': forms.Select(attrs={'class': 'form-control'}),
        }

class OrganizationForm(forms.ModelForm):
    class Meta:
        model = Organizations
        fields = ['name', 'url_in_system', 'region', 'district']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'url_in_system': forms.URLInput(attrs={'class': 'form-control'}),
            'region': forms.Select(attrs={'class': 'form-control'}),
            'district': forms.Select(attrs={'class': 'form-control'}),
        }

class DepartmentsForm(forms.ModelForm):
    class Meta:
        model = Departments
        fields = "__all__"


class PersonsForm(forms.ModelForm):
    class Meta:
        model = Persons
        fields = "__all__"

class QuestionForm(forms.ModelForm):
    class Meta:
        model = Question
        fields = "__all__"

class AnswerForm(forms.ModelForm):
    class Meta:
        model = Answer
        fields = "__all__"

class SurveyForm(forms.ModelForm):
    class Meta:
        model = Survey
        fields = "__all__"

class QuestionInSurveyForm(forms.ModelForm):
    class Meta:
        model = QuestionInSurvey
        fields = "__all__"

class SurveyParticipantForm(forms.ModelForm):
    class Meta:
        model = SurveyParticipant
        fields = "__all__"

class ParticipantResponseForm(forms.ModelForm):
    class Meta:
        model = ParticipantResponse
        fields = "__all__"
