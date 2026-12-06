"""
Apply `app_nova/sql/supabase_schema.sql` to the Supabase database.

    python manage.py supabase_schema

Reads SUPABASE_DATABASE_PASSWORD and SUPABASE_URL from .env. Safe to run
more than once: every statement is guarded or replaced in place.
"""

from pathlib import Path

import psycopg
from decouple import config
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

SCHEMA = Path(settings.BASE_DIR) / "app_nova" / "sql" / "supabase_schema.sql"


class Command(BaseCommand):
    help = "Create the play_requests, scrims and players tables on Supabase."

    def handle(self, *args, **options):
        password = config("SUPABASE_DATABASE_PASSWORD", default="")
        if not password:
            raise CommandError("SUPABASE_DATABASE_PASSWORD is missing from .env")

        host = settings.SUPABASE_URL.replace("https://", "").rstrip("/")
        project = host.split(".")[0]
        dsn = f"postgresql://postgres:{password}@db.{project}.supabase.co:5432/postgres"

        sql = SCHEMA.read_text(encoding="utf-8")

        with psycopg.connect(dsn, connect_timeout=20) as connection:
            with connection.cursor() as cursor:
                cursor.execute(sql)
            connection.commit()

        self.stdout.write(self.style.SUCCESS("Supabase schema applied."))
