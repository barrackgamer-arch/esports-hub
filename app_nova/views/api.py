import json, re

from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ObjectDoesNotExist
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.models import User
from django.db import transaction

# -------------------------------------------
from _logger import get_logger

log = get_logger(__name__)
# -------------------------------------------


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
        log.error(f"Profile not found for user {user.username} (ID: {user.pk})")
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
        log.error(f"Profile not found for user {user.username} (ID: {user.pk})")
        return JsonResponse(
            {'error': 'Profile not found for this user! Contact Support ASAP.'}, status=404
        )

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        log.error(f"update_profile:: Invalid JSON Data for user {user.username} (ID: {user.pk})")
        return JsonResponse({'error': 'Invalid JSON Data! Contact Support ASAP.'}, status=400)

    username = (data["username"].strip() if "username" in data else user.username)
    first_name = (data["firstName"].strip() if "firstName" in data else user.first_name)
    last_name = (data["lastName"].strip() if "lastName"  in data else user.last_name)
    email_addr = (data["email"].strip().lower() if "email" in data else user.email)
    bio = (data["bio"].strip() if "bio" in data else user_profile.bio)
    avatar_url = data.get("avatar") or None

    # ----- Validation -----
    if not first_name or not last_name:
        return JsonResponse(
            {'error': 'Missing required fields! First & Last Name are required.'}, status=400
        )

    if not (3 <= len(first_name) <= 30) or not (3 <= len(last_name) <= 30):
        return JsonResponse(
            {'error': 'First name and last name must be between 3 and 30 characters'},
            status=400,
        )

    if not (3 <= len(username) <= 20):
        return JsonResponse(
            {'error': 'Username must be between 3 and 20 characters'}, status=400
        )

    if email_addr and not is_valid_email(email_addr):
        return JsonResponse({'error': 'Invalid email address!'}, status=400)

    if email_addr != user.email and User.objects.filter(email__iexact=email_addr).exists():
        return JsonResponse(
            {'error': 'This email is already registered, kindly login.'}, status=400
        )

    if username != user.username and User.objects.filter(
        username__iexact=username
    ).exclude(pk=user.pk).exists():
        return JsonResponse({'error': 'This username is already taken.'}, status=400)

    try:
        with transaction.atomic():
            user.username = username
            user.first_name = first_name
            user.last_name = last_name
            user.email = email_addr
            user.save()

            user_profile.bio = bio
            if avatar_url:
                user_profile.avatar = avatar_url
            user_profile.save()
    except Exception:
        return JsonResponse(
            {'error': 'Profile update failed, please try again.'}, status=500
        )

    return JsonResponse({'message': 'Profile updated successfully'}, status=200)


@require_http_methods(["POST"])
@login_required(login_url='/login/')
def reset_profile(request):
    user = request.user

    try:
        user_profile = user.profile
    except ObjectDoesNotExist:
        log.error(f"reset_profile:: Invalid JSON Data for user {user.username} (ID: {user.pk})")
        return JsonResponse(
            {'error': 'Profile not found for this user! Contact Support ASAP.'}, status=404
        )

    user_profile.avatar = None
    user_profile.bio = "Hey there! I am a member of Esport."
    user_profile.save()

    return JsonResponse({'message': 'Profile reset was completed successfully'}, status=200)
