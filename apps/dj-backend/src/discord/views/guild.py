from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication

from discord.models import DiscordGuild
from discord.serializers import DiscordGuildSerializer


class DiscordGuildView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request, guild_id: str):
        try:
            guild = DiscordGuild.objects.get(guild_id=guild_id)
            return Response(DiscordGuildSerializer(guild).data)
        except DiscordGuild.DoesNotExist:
            return Response({"error": "Guild not found"}, status=404)


class DiscordGuildRole(APIView):
    """gets all the roles for a guild"""

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request, guild_id: str):
        try:
            guild = DiscordGuild.objects.get(guild_id=guild_id)
            roles = guild.roles.all()
            return Response([role.to_json() for role in roles])
        except DiscordGuild.DoesNotExist:
            return Response({"error": "Guild not found"}, status=404)
