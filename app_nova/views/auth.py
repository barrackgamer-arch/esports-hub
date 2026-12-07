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

try:
    from supabase_auth.errors import AuthApiError
except ImportError:  # optional dependency: without it no Supabase session is made

    class AuthApiError(Exception):
        """Placeholder so the import never breaks a slim deployment."""

from app_nova.models import Profile
from app_nova.supabase_client import SupabaseNotConfigured, service_client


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
        return JsonResponse({'error': 'Invalid JSON'}, status=400)

    next_page = request.GET.get("next")
    if (next_page is not None and next_page != ''):
        next_page = next_page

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
    if next_page and url_has_allowed_host_and_scheme(
        next_page,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        redirect_url = next_page.lower()
    else:
        redirect_url = '/u/dashboard/'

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
# SUPABASE SESSION
# --------------------------------
def supabase_session(email, password):
    """
    Sign the player in against Supabase Auth and return its tokens.

    The hub account still lives in Django; this only proves the player owns
    the email, and the token is what Supabase uses to apply its row level
    security policies.
    """
    if not email or not password:
        return {'ok': False, 'error': 'Email and password are required'}

    try:
        session = service_client().auth.sign_in_with_password(
            {'email': email, 'password': password}
        )
    except SupabaseNotConfigured:
        return {'ok': False, 'error': 'Supabase is not configured'}
    except AuthApiError as error:
        return {'ok': False, 'error': str(getattr(error, 'message', None) or 'Invalid credentials')}
    except Exception:
        return {'ok': False, 'error': 'Could not reach Supabase, try again.'}

    auth = getattr(session, 'session', session)
    access_token = getattr(auth, 'access_token', None)
    if not access_token:
        return {'ok': False, 'error': 'Invalid credentials'}

    return {
        'ok': True,
        'access_token': access_token,
        'refresh_token': getattr(auth, 'refresh_token', None),
        'expires_in': getattr(session, 'expires_in', None),
    }


# ---------------------------------------------------------------------------
# AUTH HTMLS Renders
# --------------------------------
def register_html(request):
    return render(request, "auth/register.html")


def login_html(request):
    return render(request, "auth/login.html")