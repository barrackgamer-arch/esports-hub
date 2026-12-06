from app_nova.models import Profile
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required


# -------------------------------------------
from _logger import get_logger

log = get_logger(__name__)
# -------------------------------------------


def index_home(request):
    return render(request, 'index.html')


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