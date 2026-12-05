from django.shortcuts import render, redirect
from datetime import datetime
from django.contrib.auth.decorators import login_required
from app_nova.models import Profile


def index_home(request):
    now_ = datetime.now()
    return render(request, 'index.html', context={'now': now_})


@login_required(login_url='/login/')
def dashboard(request):
    user_profile, _ = Profile.objects.get_or_create(
        user=request.user,
        defaults={'bio': "Hey there! I am a member of Esport."},
    )
    return render(request, 'dashboard.html', {'user': request.user, 'profile': user_profile})


@login_required(login_url='/login/')
def profile(request):
    # profile + user data will be loaded via api
    return render(request, 'profile.html')