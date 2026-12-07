"""
WSGI entry point for Vercel.

The Python runtime looks for a module level `app` in the project root and
serves every route through it, so this file only wires Django up.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "pr_nova.settings")

app = get_wsgi_application()
