import json, re

from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ObjectDoesNotExist
from django.views.decorators.http import require_http_methods


EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')


def is_valid_email(email):
    if not email:
        return False
    if not (13 <= len(email) <= 50):
        return False
    return bool(EMAIL_REGEX.fullmatch(email))



@require_http_methods(["GET"])
@login_required(login_url='/login/')
def profile_data(request):
    user = request.user

    try:
        user_profile = user.profile
    except ObjectDoesNotExist:
        return JsonResponse(
            {'error': 'Profile not found for this user! Contact Support ASAP.'}, status=404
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


@require_http_methods(["POST"])
@login_required(login_url='/login/')
def update_profile(request):
    user = request.user

    try:
        user_profile = user.profile
    except ObjectDoesNotExist:
        return JsonResponse(
            {'error': 'Profile not found for this user! Contact Support ASAP.'}, status=404
        )

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON Data! Contact Support ASAP.'}, status=400)

    first_name = (data.get('firstName') or user.first_name).strip()
    last_name = (data.get('lastName') or user.last_name).strip()
    email_addr = (data.get('email') or user.email).strip().lower()
    bio = (data.get('bio') or 'Hey there! I am a member of Esport.').strip()
    avatar_url = data.get('avatar') or None

    if not all([first_name, last_name]):
        return JsonResponse({'error': 'Missing required fields! First & Last Name are required.'}, status=400)

    if email_addr and not is_valid_email(email_addr):
        return JsonResponse({'error': 'Invalid email address!'}, status=400)

    user.first_name = first_name
    user.last_name = last_name
    user.email = email_addr
    user.save()

    user_profile.bio = bio
    if avatar_url:
        user_profile.avatar = avatar_url
    user_profile.save()

    return JsonResponse({'message': 'Profile updated successfully'}, status=200)


@require_http_methods(["POST"])
@login_required(login_url='/login/')
def reset_profile(request):
    user = request.user

    try:
        user_profile = user.profile
    except ObjectDoesNotExist:
        return JsonResponse(
            {'error': 'Profile not found for this user! Contact Support ASAP.'}, status=404
        )

    user_profile.avatar = None
    user_profile.bio = "Hey there! I am a member of Esport."
    user_profile.save()

    return JsonResponse({'message': 'Profile reset was completed successfully'}, status=200)
