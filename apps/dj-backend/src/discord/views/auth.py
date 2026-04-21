from django.shortcuts import redirect, reverse
from django.views import View
from django.conf import settings
from django.utils import timezone
from django.contrib.auth.models import User

from backend.mixins import RefreshTokenMixin
from discord.client import DiscordAPIClient, DiscordOAuthClient
from discord.models import DiscordUser
from discord.schemas import DiscordUserSchema

from urllib.parse import urlencode
from datetime import timedelta
import requests


def get_oauth_redirect(request):
    path = reverse("discord:login")
    return request.build_absolute_uri(path)


class DiscordUserCreateUpdateMixin:
    model = DiscordUser

    def create_or_update_user(self, token_data: dict, user_data: DiscordUserSchema) -> DiscordUser:
        expires_at = timezone.now() + timedelta(seconds=token_data["expires_in"])
        dj_user, _ = User.objects.get_or_create(username=user_data.id)
        disc_user, _ = self.model.objects.update_or_create(
            discord_id=user_data.id,
            defaults={
                "user": dj_user,
                "username": user_data.username,
                "global_name": user_data.global_name,
                "avatar": user_data.avatar,
                "access_token": token_data["access_token"],
                "refresh_token": token_data["refresh_token"],
                "token_expires_at": expires_at,
                "scope": token_data["scope"],
            },
        )
        return disc_user


class DiscordLoginView(View, DiscordUserCreateUpdateMixin, RefreshTokenMixin):

    def dispatch(self, request, **kwargs):
        self.code = request.GET.get("code")
        return super().dispatch(request, **kwargs)

    def get(self, request, *args, **kwargs):
        if not self.code:
            return redirect(reverse("discord:oauth"))

        token_data = DiscordOAuthClient.exchange_code(
            code=self.code,
            client_id=settings.DISCORD_CLIENT_ID,
            client_secret=settings.DISCORD_CLIENT_SECRET,
            redirect_uri=get_oauth_redirect(request),
        )
        user_data = DiscordAPIClient(token_data["access_token"]).get_current_user()
        discord_user = self.create_or_update_user(token_data, user_data)

        tokens = self.get_tokens_for_user(discord_user.user)
        params = urlencode({"access": tokens["access"], "refresh": tokens["refresh"]})
        return redirect(f"{settings.FRONTEND_URL}/auth/callback?{params}")


class DiscordOAuthView(View):
    def get(self, request, *args, **kwargs):
        url = DiscordOAuthClient.build_oauth_url(
            client_id=settings.DISCORD_CLIENT_ID,
            redirect_uri=get_oauth_redirect(request),
        )
        return redirect(url)
