"""
Thin JSON proxy between the hub frontend and Supabase.

The browser sends a session token in the `x-sb-token` header. That token is
forwarded to Supabase, whose row level security then decides what the player
may read or write. No service key ever reaches the page.

Routes live in `app_nova/views/supabase_api.py`; this module only shapes the
requests and translates Supabase errors into the JSON the page expects.
"""

import json

from django.contrib.auth import login, logout
from django.http import JsonResponse
from postgrest.exceptions import APIError

from app_nova.supabase_client import (
    SupabaseNotConfigured,
    auth_client,
    public_config,
    service_client,
)
from app_nova.views.auth import supabase_session

# Only the tables the workspace uses. Anything else is refused before the
# token is spent, so a mistyped table name fails fast and loudly.
ALLOWED_TABLES = frozenset({"play_requests", "scrims", "players"})


def _body(request):
    try:
        return json.loads(request.body or b"{}")
    except json.JSONDecodeError:
        return None


def config_view(request):
    payload = public_config()
    payload["session"] = request.session.get("sb_access_token")
    return JsonResponse(payload)


def session_view(request):
    """Sign in or out of Supabase and bind it to the Django session."""
    if request.method != "POST":
        return JsonResponse({"error": "Method not allowed"}, status=405)

    data = _body(request) or {}
    action = (data.get("action") or "").strip()

    if action == "signin":
        result = supabase_session(data.get("email"), data.get("password"))
        if not result.get("ok"):
            return JsonResponse(result, status=401)

        user = login_from_access_token(result["access_token"])
        if user is None:
            return JsonResponse({"ok": False, "error": "This email has no hub account yet."}, status=403)

        login(request, user)
        request.session["sb_access_token"] = result["access_token"]
        return JsonResponse({key: value for key, value in result.items() if key != "access_token"})

    if action == "signout":
        request.session.pop("sb_access_token", None)
        logout(request)
        return JsonResponse({"ok": True})

    return JsonResponse({"error": "Unsupported action"}, status=400)


def login_from_access_token(access_token):
    """Match a Supabase session to the Django player of the same email."""
    from django.contrib.auth.models import User

    email = access_token_email(access_token)
    if not email:
        return None

    return User.objects.filter(email__iexact=email, is_active=True).first()


def access_token_email(access_token):
    """
    Ask Supabase who the token belongs to.

    Verifying with Supabase rather than decoding locally keeps forged tokens
    out, and it works with both the HS256 and the newer ES256 signing keys.
    """
    try:
        result = service_client().auth.get_user(access_token)
    except SupabaseNotConfigured:
        return None
    except Exception:
        return None

    user = getattr(result, "user", None)
    return getattr(user, "email", None)


def request_view(request):
    """Run one table operation on behalf of the signed in player."""
    if request.method != "POST":
        return JsonResponse({"error": "Method not allowed"}, status=405)

    payload = _body(request)
    if payload is None:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    token = request.headers.get("x-sb-token", "")
    if not token:
        return JsonResponse({"error": "Missing session token"}, status=401)

    table = (payload.get("table") or "").strip()
    action = (payload.get("action") or "select").strip()
    if not table:
        return JsonResponse({"error": "Missing table"}, status=400)
    if table not in ALLOWED_TABLES:
        return JsonResponse({"error": "Unknown table: %s" % table}, status=400)

    try:
        client = auth_client(token)
        query = client.table(table)
    except SupabaseNotConfigured:
        return JsonResponse({"error": "Supabase is not configured", "configured": False}, status=503)

    try:
        result = _run(query, action, payload)
    except APIError as error:
        status = error.code if isinstance(error.code, int) else 400
        return JsonResponse({"error": str(error.message), "code": error.code}, status=status)
    except ValueError as error:
        return JsonResponse({"error": str(error)}, status=400)

    return JsonResponse({"data": result.data or []}, safe=False)


def _run(query, action, payload):
    filters = payload.get("filters") or {}
    columns = payload.get("columns") or "*"

    if action == "select":
        statement = query.select(columns)
        for key, value in filters.items():
            statement = statement.eq(key, value)
        return statement.execute()

    if action == "insert":
        return query.insert(payload.get("rows") or []).execute()

    if action == "update":
        statement = query.update(payload.get("rows") or {})
        for key, value in filters.items():
            statement = statement.eq(key, value)
        return statement.execute()

    if action == "delete":
        statement = query.delete()
        for key, value in filters.items():
            statement = statement.eq(key, value)
        return statement.execute()

    raise ValueError("Unsupported action: %s" % action)
