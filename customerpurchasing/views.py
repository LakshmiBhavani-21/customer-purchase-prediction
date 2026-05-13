from django.shortcuts import render, HttpResponse
from django.contrib import messages
from users.models import UserRegistrationModel


def index(request):
    return render(request, 'index.html', {})

def AdminLogin(request):
    return render(request, 'AdminLogin.html', {})

def UserLogin(request):
    return render(request, 'UserLogin.html', {})

def pwa_manifest(request):
    return render(request, 'manifest.json', content_type='application/json')

def service_worker(request):
    return render(request, 'sw.js', content_type='application/javascript')

