from django import forms
from app.models import Users

class UserCreateForm(forms.ModelForm):

    class Meta:
        model = Users
        fields =  "__all__"

    def save(self, commit = True):
        user = super().save(commit = False)
        if commit:
            user.set_password(self.cleaned_data['password'])
            user.save()
            return user


class LoginForm(forms.Form):
    
    username = forms.CharField(max_length=250, widget=forms.TextInput(attrs={'class':'username-input','placeholder':'Username'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class':'password-input','placeholder':'Parolni kiriting:'}))

    def clean_password(self):
        password = self.cleaned_data.get('password')
        if len(password) < 8:
            raise forms.ValidationError(_('Parol kamida 8 belgi bo\'lishi kerak'))
        return password