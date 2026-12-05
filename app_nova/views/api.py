from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ObjectDoesNotExist
from django.views.decorators.http import require_http_methods



@require_http_methods(["GET"])
@login_required(login_url='/login/')
def profile_data(request):
    user = request.user

    try:
        user_profile = user.profile
    except ObjectDoesNotExist:
        return JsonResponse(
            {'error': 'Profile not found for this user'}, status=404
        )

    context = {
        "username": user.username,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "email": user.email,
        "avatar": user_profile.avatar.url if user_profile.avatar else None,
        "bio": user_profile.bio,
        "date_joined": user.date_joined.isoformat(),
    }

    return JsonResponse(context, status=200)