from django.contrib.auth import authenticate, login, logout
from django.shortcuts import render, redirect
from django.views import View
from .forms import UserCreateForm, LoginForm

class UserCreateView(View):

    def get(self, request):
        form = UserCreateForm()
        context = {
            'form':form,
        }
        return render(request, 'accounts/register.html', context)

    def post(self, request):
        form = UserCreateForm(data=request.POST)
        if form.is_valid():
            form.save()
            return redirect('app:home')
        context = {
            'form':form,
        }
        return render(request, 'accounts/register.html', context)


class LoginView(View):

    def get(self, request):
        form = LoginForm()
        context = {
            'form':form,
        }
        return render(request, 'accounts/login.html',context)

    def post(self, request):
        form = LoginForm(data=request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('app:home')
            else:
                form.add_error(None, 'Noto\'g\'ri ma\'lumotlar')
        context = {
            'form':form,
        }
        return render(request, "accounts/login.html", context)

class LogoutView(View):
    def get(self, request):
        logout(request)
        return redirect('accounts:login')

    def post(self, request):
        logout(request)
        return redirect('accounts:login')