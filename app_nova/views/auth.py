"""
Authentication logic where we will receive req from our allowed host.

register json:
{
  "firstName": "", "lastName": "", "username": "", "email": "",
  "password": "", "agreedToTerms": true, "confirmPassword": ""
}

login json:
{
  "email": "",
  "password": ""
}
"""

import json
import re

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import (
    authenticate, login as auth_login, logout as auth_logout
    )
from django.utils.http import url_has_allowed_host_and_scheme
from django.contrib.auth.models import User
from django.db import transaction
from django.shortcuts import render

from app_nova.models import Profile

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


# ---------------------------------------------------------------------------
# REGISTER 
# --------------------------------
@csrf_exempt
def register_view(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        log.error(f"register_view:: Invalid JSON Data {request.body}")
        return JsonResponse({'error': 'Invalid JSON Data! Contact Support ASAP.'}, status=400)

    first_name = (data.get('firstName') or '').strip()
    last_name = (data.get('lastName') or '').strip()
    email_addr = (data.get('email') or '').strip().lower()
    username = (data.get('username') or '').strip()
    password = data.get('password') or ''
    confirm_password = data.get('confirmPassword') or ''
    agreed_to_terms = data.get('agreedToTerms')

    if not all([first_name, last_name, email_addr, username, password, confirm_password]):
        return JsonResponse({'error': 'Missing required fields'}, status=400)

    if agreed_to_terms is not True:
        return JsonResponse(
            {'error': 'We can not create this account due to failure to agree to our terms.'},
            status=400,
        )

    if password != confirm_password:
        return JsonResponse({'error': 'Passwords do not match'}, status=400)

    if not is_valid_email(email_addr):
        return JsonResponse(
            {'error': 'This email looks invalid, use your correct email'}, status=400
        )

    if User.objects.filter(email__iexact=email_addr).exists():
        return JsonResponse(
            {'error': 'This email is already registered, kindly login.'}, status=400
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

    if User.objects.filter(username__iexact=username).exists():
        return JsonResponse({'error': 'This username is already taken.'}, status=400)

    if not (4 <= len(password) <= 30):
        return JsonResponse(
            {'error': 'Password must be 4 to 30 characters long!'}, status=400
        )

    try:
        with transaction.atomic():
            # create_user internally hashes the password.
            user = User.objects.create_user(
                username=username,
                first_name=first_name,
                last_name=last_name,
                email=email_addr,
                password=password,
            )
            Profile.objects.create(
                user=user,
                agreed_to_terms=agreed_to_terms,
                bio="Hey there! I am a member of Esport.",
            )
    except Exception:
        log.error(f"register_view:: Registration failed for {email_addr} - {username}")
        return JsonResponse({'status': False, 'error': 'Registration failed, please try again.'}, status=500)

    return JsonResponse({'status': True, 'message': 'User registered successfully', 'redirect_url': '/u/dashboard'}, status=201)


# ---------------------------------------------------------------------------
# LOGIN 
# --------------------------------
@csrf_exempt
def login_view(request):
    """
    Accepts JSON: {"email": "...", "password": "..."}
    Looks up the User by email, then authenticates by that user's username.
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        log.error(f"login_view:: Invalid JSON Data {request.body}")
        return JsonResponse({'error': 'Invalid JSON'}, status=400)

    raw_next = (request.GET.get("next") or data.get("next") or "").strip()

    email_addr = (data.get('email') or '').strip().lower()
    password = data.get('password') or ''

    if not email_addr or not password:
        return JsonResponse({'error': 'Email and password are required'}, status=400)

    # Find the user by email (case-insensitive).
    user_obj = User.objects.filter(email__iexact=email_addr).only('username').first()
    if user_obj is None:

        # Generic message so we don't reveal whether the email exists.
        return JsonResponse({'error': 'Invalid credentials!'}, status=401)

    # authenticate() expects username, so we'll pass the username we found.
    user = authenticate(request, username=user_obj.username, password=password)

    if user is None:
        return JsonResponse({'error': 'Invalid credentials'}, status=401)

    if not user.is_active:
        return JsonResponse({'error': 'This account is disabled'}, status=403)

    auth_login(request, user)

    # Only allow nxt_pg if the url is to our host
    print(raw_next)
    if raw_next and url_has_allowed_host_and_scheme(
        raw_next,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        redirect_url = raw_next
    else:
        redirect_url = "/u/dashboard/"

    return JsonResponse(
        {
            'message': 'Login successful',
            'redirect_url': redirect_url,
            'user': {
                'id': user.pk,
                'username': user.username,
                'email': user.email,
            },
        },
        status=200,
    )


# ---------------------------------------------------------------------------
# LOGOUT
# --------------------------------
@csrf_exempt
def logout_view(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    auth_logout(request)
    return JsonResponse({'message': 'Logged out', 'redirect_url': '/login/'}, status=200)


# ---------------------------------------------------------------------------
# AUTH HTMLS Renders
# --------------------------------
def register_html(request):
    return render(request, "auth/register.html")


def login_html(request):
    return render(request, "auth/login.html")