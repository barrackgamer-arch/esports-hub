from django.db import models
from django.contrib.auth.models import User
import secrets, uuid
from app_nova.conf import GAME_CHOICES

"""
class User(models.Model):
* username
* first_name
* last_name
* email
* password
* groups
* user_permissions
* is_staff
* is_superuser
* is_active
* last_login
* date_joined
"""

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, primary_key=True)
    agreed_to_terms = models.BooleanField(default=True)
    bio = models.TextField(max_length=1200, default="Hey there! I am a member of Esport.")
    avatar = models.URLField(blank=True, null=True)


def generate_team_code():
    """8-char URL-safe invite code, e.g. 'K7Qm2XpA'."""
    return secrets.token_urlsafe(6)


class Team(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=50)
    team_code = models.CharField(
        max_length=12,
        unique=True,
        editable=False,
        default=generate_team_code,
    )
    captain = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="captained_teams",
    )
    creator = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_teams",
    )
    game_type = models.CharField(
        max_length=20,
        choices=GAME_CHOICES,
        default="OTHER",
    )
    team_icon = models.URLField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} [{self.game_type}]"
