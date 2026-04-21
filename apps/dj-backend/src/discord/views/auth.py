from django.shortcuts import redirect, reverse
from django.views import View
from django.conf import settings
from django.utils import timezone
from django.contrib.auth.models import User

from backend.mixins import RefreshTokenMixin
from discord.api import DiscordAPIClient
from discord.models import DiscordUser

from urllib.parse import urlencode
from datetime import timedelta
import requests


def get_oauth_redirect(request):
    path = reverse("discord:login")
    return request.build_absolute_uri(path)


class DiscordUserCreateUpdateMixin:
    model = DiscordUser

    def create_or_update_user(self, token_data: dict, user_data: dict) -> DiscordUser:
        expires_at = timezone.now() + timedelta(seconds=token_data["expires_in"])
        dj_user, _ = User.objects.get_or_create(username=user_data["id"])
        disc_user, _ = self.model.objects.update_or_create(
            discord_id=user_data["id"],
            defaults={
                "user": dj_user,
                "username": user_data["username"],
                "global_name": user_data.get("global_name"),
                "avatar": user_data.get("avatar"),
                "access_token": token_data["access_token"],
                "refresh_token": token_data["refresh_token"],
                "token_expires_at": expires_at,
                "scope": token_data["scope"],
            },
        )
        return disc_user


class DiscordLoginView(View, DiscordUserCreateUpdateMixin, RefreshTokenMixin):
    OAUTH2_TOKEN_ENDPOINT = "https://discord.com/api/oauth2/token"

    def dispatch(self, request, **kwargs):
        self.code = request.GET.get("code")
        return super().dispatch(request, **kwargs)

    def get(self, request, *args, **kwargs):
        if not self.code:
            return redirect(reverse("discord:oauth"))

        token_data = self.get_exchange_data()
        user_data = DiscordAPIClient(token_data["access_token"]).get_current_user()
        discord_user = self.create_or_update_user(token_data, user_data)

        tokens = self.get_tokens_for_user(discord_user.user)
        params = urlencode({"access": tokens["access"], "refresh": tokens["refresh"]})
        return redirect(f"{settings.FRONTEND_URL}/auth/callback?{params}")

    def get_exchange_data(self):
        data = {
            "client_id": settings.DISCORD_CLIENT_ID,
            "client_secret": settings.DISCORD_CLIENT_SECRET,
            "grant_type": "authorization_code",
            "code": self.code,
            "redirect_uri": get_oauth_redirect(self.request),
        }
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        response = requests.post(self.OAUTH2_TOKEN_ENDPOINT, data=data, headers=headers)
        response.raise_for_status()
        return response.json()


class DiscordOAuthView(View):
    OAUTH2_AUTHORIZE_ENDPOINT = "https://discord.com/oauth2/authorize"
    SCOPES = ["identify"]

    def get(self, request, *args, **kwargs):
        return redirect(self.build_oauth_url(request))

    def build_oauth_url(self, request):
        params = {
            "client_id": settings.DISCORD_CLIENT_ID,
            "response_type": "code",
            "scope": " ".join(self.SCOPES),
            "redirect_uri": get_oauth_redirect(request),
        }
        return f"{self.OAUTH2_AUTHORIZE_ENDPOINT}?{urlencode(params)}"
