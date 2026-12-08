import json
from django.http import JsonResponse
from django.shortcuts import render
#from django.views.decorators.csrf import csrf_exempt
from app_nova.models import Team
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ObjectDoesNotExist
from django.views.decorators.http import require_http_methods
from app_nova.conf import GAME_CHOICES


# -----------------------------------
from _logger import get_logger

log = get_logger(__name__)
# -----------------------------------
"""
Lets:
1. render html (teams)
2. add api to CRUD specific Team

-C -> create
-R -> read
-U -> update
-D -> delete
"""


# -R permitted to self teams
@require_http_methods(["GET"])
@login_required(login_url='/login/')
def team_dashboard(request):
    user = request.user
    teams = Team.objects.filter(captain=user) | Team.objects.filter(creator=user)
    context = {
        "game_choices": GAME_CHOICES,
        "teams": teams,
    }
    return render(request, "teams/dashboard.html", context)


# -R all teams, for joining
@require_http_methods(["GET"])
@login_required(login_url='/login/')
def team_list(request):
    teams = Team.objects.all()
    context = {
        "teams": teams,
    }
    return render(request, "teams/list.html", context)