import re
from captcha.fields import CaptchaField
from django import forms
from django.core.exceptions import ValidationError
from app.models import Departments, Persons


def sanitize_text(value):
    """
    XSS va zararli belgilarni tozalovchi funksiya.
    HTML teglari va potentsial zararli belgilarni olib tashlaydi.
    """
    if not value:
        return value
    value = re.sub(r'<.*?>', '', value)
    value = re.sub(r'[<>]', '', value)
    value = re.sub(r'\s+', ' ', value).strip()
    return value


class VoteForm(forms.Form):
    department_id = forms.ModelChoiceField(
        queryset=Departments.objects.none(),
        label="Bo‘limni tanlang",
        required=True
    )
    person_id = forms.ModelChoiceField(
        queryset=Persons.objects.none(),
        label="Xizmat ko‘rsatgan xodimni tanlang",
        required=True
    )
    fullname = forms.CharField(
        label="F.I.SH",
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    phone = forms.CharField(
        label="Telefon raqam",
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    email = forms.EmailField(
        label="Email",
        required=False,
        widget=forms.EmailInput(attrs={'class': 'form-control'})
    )
    captcha = CaptchaField(
        label="Rasmdagi harflarni kiriting."
    )

    def __init__(self, *args, **kwargs):
        organization = kwargs.pop('organization', None)
        super().__init__(*args, **kwargs)
        if organization:
            self.fields['department_id'].queryset = Departments.objects.filter(organization=organization)
            self.fields['person_id'].queryset = Persons.objects.filter(
                departmentID__organization=organization
            )

    def clean_fullname(self):
        fullname = sanitize_text(self.cleaned_data.get('fullname', ''))
        if len(fullname) > 100:
            raise ValidationError("Ism uzunligi 100 belgidan oshmasin.")
        if re.search(r'[<>/\\;{}$%^*]', fullname):
            raise ValidationError("Ismda ruxsat etilmagan belgilar mavjud.")
        return fullname

    def clean_phone(self):
        phone = sanitize_text(self.cleaned_data.get('phone', ''))
        if phone and not re.match(r'^[0-9+\-()\s]+$', phone):
            raise ValidationError("Telefon raqam formati noto‘g‘ri.")
        return phone

    def clean_email(self):
        email = sanitize_text(self.cleaned_data.get('email', ''))
        return email

    def clean(self):
        cleaned_data = super().clean()
        department = cleaned_data.get('department_id')
        person = cleaned_data.get('person_id')

        # Bo‘lim-xodim o‘zaro mosligini tekshirish
        if person and department and person.departmentID != department:
            raise ValidationError("Tanlangan xodim ushbu bo‘limga tegishli emas.")
        return cleaned_data
