"""
Supabase access for the hub.

Two clients are exposed:

* `service_client()` uses the secret key and bypasses row level security.
  It belongs on the server only, for writes made by Django.
* `auth_client(access_token)` carries a signed in player's JWT, so every
  query is filtered by the policies defined in the dashboard.

Everything is optional: when the keys are absent the hub keeps using its
local database and the dashboard falls back to on-device storage.
"""

from django.conf import settings

try:
    from supabase import create_client
except ImportError:  # the package is optional in slim deployments
    create_client = None


class SupabaseNotConfigured(RuntimeError):
    """Raised when a view needs Supabase but the environment has no keys."""


def is_configured():
    if create_client is None:
        return False
    return bool(settings.SUPABASE_URL and settings.SUPABASE_ANON_KEY)


def _build(key):
    if not is_configured():
        raise SupabaseNotConfigured("Supabase keys are missing from the environment.")

    return create_client(settings.SUPABASE_URL, key)


def service_client():
    return _build(settings.SUPABASE_SERVICE_KEY or settings.SUPABASE_ANON_KEY)


def auth_client(access_token):
    client = _build(settings.SUPABASE_ANON_KEY)
    client.postgrest.auth(access_token)
    return client


def public_config():
    """Values the browser needs to talk to Supabase directly."""
    return {
        "url": settings.SUPABASE_URL,
        "key": settings.SUPABASE_ANON_KEY,
        "configured": is_configured(),
    }
