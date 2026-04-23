from rest_framework.views import APIView
from rest_framework.viewsets import ViewSet
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.exceptions import NotFound

from backend.permissions import IsInternalService
from discord.permissions import IsGuildOwner
from discord.models import DiscordGuild
from discord.serializers import DiscordGuildSerializer
from discord.client import DiscordBotClient, DiscordAPIClient


class DiscordGuildViewSetMixin:
    """Shared utilities for guild-related ViewSets."""

    def get_guild_or_404(self, guild_id: str) -> DiscordGuild:
        try:
            return DiscordGuild.objects.get(guild_id=guild_id)
        except DiscordGuild.DoesNotExist:
            raise NotFound(detail="Guild not found")


class DiscordGuildUserQueryViewSet(DiscordGuildViewSetMixin, ViewSet):
    """
    Read-only endpoints for querying authorization state of a guild.
    All users should be able to query these endpoints for any guild.
    """

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def list(self, request):
        """Returns all guilds the authenticated user is the owner of"""

        user_client = DiscordAPIClient(request.user.discord.access_token)
        bot_client = DiscordBotClient()

        bot_guild_ids = [g.id for g in bot_client.get_guilds()]
        user_guilds = user_client.get_guilds()
        user_guilds = [g for g in user_guilds if g.id in bot_guild_ids]

        return Response([guild.model_dump(exclude={"owner"}) for guild in user_guilds if guild.owner])

    @action(detail=True, methods=["get"], url_path="is-owner")
    def is_owner(self, request, pk=None):
        guild = self.get_guild_or_404(pk)
        return Response({"is_owner": request.user.id == guild.owner_id})

    @action(detail=True, methods=["get"], url_path="has-permission")
    def has_permission(self, request, pk=None):
        """
        searchParams: permission (intflag value of MusicPermission)
        """
        permission = request.query_params.get("permission")
        if not permission:
            return Response({"error": "'permission' query param is required"}, status=400)

        guild = self.get_guild_or_404(pk)
        bot_client = DiscordBotClient()
        result = bot_client.check_permission(guild.guild_id, request.user.id, permission)
        return Response({"has_permission": result})


class DiscordGuildQueryAdminViewSet(DiscordGuildViewSetMixin, ViewSet):
    """
    Read-only endpoints for querying authorization state of a guild.
    All admin level users should be able to query these endpoints for any guild.
    """

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated, IsGuildOwner]

    @action(detail=True, methods=["get"], url_path="roles")
    def get_roles(self, request, pk=None):
        bot_client = DiscordBotClient()
        roles = bot_client.get_guild_roles(pk)
        return Response([r.model_dump() for r in roles])
