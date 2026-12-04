from django.db import models
from django.contrib.auth.models import User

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