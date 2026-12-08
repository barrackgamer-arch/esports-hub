"""
URL configuration for pr_nova project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include

# -------------------------------------------------------
# Mother app, carries  general pages & logics like dash
# auth, terms, privacy...
from app_nova.views import index, auth, api, teams
# -------------------------------------

urlpatterns = [
    path('admin/', admin.site.urls),
]


# -------------------------------------------------------
# Mother app
urlpatterns += [
    path("api/register/", auth.register_view, name="register_view"),
    path("api/login/", auth.login_view, name="login_view"),
    path("api/logout/", auth.logout_view, name="logout_view"),

    path("api/u/profile/data", api.profile_data, name="profile_data"),
    path("api/u/profile/update", api.update_profile, name="update_profile"),
    path("api/u/profile/reset", api.reset_profile, name="reset_profile"),

    path("api/u/team/create", api.create_team, name="create_team"),
    path("api/u/team/update", api.update_team, name="update_team"),
    path("api/u/team/delete", api.delete_team, name="delete_team"),
]


urlpatterns += [
    path('', index.index_home, name='index_home'),
    path("u/profile/", index.profile, name="profile"),
    path("login/", auth.login_html, name="login_html"),
    path("register/", auth.register_html, name="register_html"),
    path("u/dashboard/", index.dashboard, name="dashboard"),
    path("u/team/list/", teams.team_list, name="team_list"),
    path("u/team/dashboard/", teams.team_dashboard, name="team_dashboard"),
]


# -------------------------------------------------------
# PES app
urlpatterns += []
# -------------------------------------------------------

# -------------------------------------------------------
# COD app
urlpatterns += []
# -------------------------------------------------------

# -------------------------------------------------------
# PUBG app
urlpatterns += []
# -------------------------------------------------------