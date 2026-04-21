from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication

from backend.permissions import IsInternalService
from discord.models import DiscordUser
from discord.serializers import DiscordUserSerializer


class DiscordProfileView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(DiscordUserSerializer(request.user.discord).data)


class DiscordUserView(APIView):
    authentication_classes = []
    permission_classes = [IsInternalService]

    def get(self, request, user_id: str):
        discord_user = DiscordUser.objects.get(discord_id=user_id)
        return Response(DiscordUserSerializer(discord_user).data)
