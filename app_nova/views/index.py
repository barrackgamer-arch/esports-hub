from django.shortcuts import render, redirect
from datetime import datetime
from django.contrib.auth.decorators import login_required


def index_home(request):
    now_ = datetime.now()
    return render(request, 'index.html', context={'now': now_})


@login_required(login_url='/login/')
def dashboard(request):
    return render(request, 'dashboard.html', {'user': request.user})