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
from app_nova.views import index, auth, supabase_api
# lyxin: profile and team views. Imported defensively so a merge that brings
# the routes without the modules cannot break every page in the project.
try:
    from app_nova.views import api as user_api
except ImportError:
    user_api = None

try:
    from app_nova.views import teams as team_views
except ImportError:
    team_views = None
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
]

# -------------------------------------------------------
# Supabase bridge: public config and the row level secure proxy
urlpatterns += [
    path("api/sb/config/", supabase_api.config_view, name="sb_config"),
    path("api/sb/session/", supabase_api.session_view, name="sb_session"),
    path("api/sb/", supabase_api.request_view, name="sb_request"),
]

# -------------------------------------------------------
# lyxin: player profile and teams. Registered only when the view module
# actually exists, so main keeps working while that branch is unmerged.
if user_api is not None:
    urlpatterns += [
        path("api/u/profile/data", user_api.profile_data, name="profile_data"),
        path("api/u/profile/update", user_api.update_profile, name="update_profile"),
        path("api/u/profile/reset", user_api.reset_profile, name="reset_profile"),
        path("api/u/team/create", user_api.create_team, name="create_team"),
        path("api/u/team/update", user_api.update_team, name="update_team"),
        path("api/u/team/delete", user_api.delete_team, name="delete_team"),
    ]

if team_views is not None:
    urlpatterns += [
        path("u/team/list/", team_views.team_list, name="team_list"),
        path("u/team/dashboard/", team_views.team_dashboard, name="team_dashboard"),
    ]

urlpatterns += [
    path('', index.index_home, name='index_home'),
    path("login/", auth.login_html, name="login_html"),
    path("register/", auth.register_html, name="register_html"),
    # The standalone profile page is replaced by the inline panel on the
    # dashboard, so it is only wired up if that branch brought it.
    path("u/dashboard/", index.dashboard, name="dashboard"),
]

if hasattr(index, "profile"):
    urlpatterns += [
        path("u/profile/", index.profile, name="profile"),
    ]


# -------------------------------------------------------
# PES app
urlpatterns += []
# -------------------------------------------------------