from rest_framework.views import APIView
from rest_framework.response import Response

from backend.permissions import IsInternalService
from discord.models import DiscordUser, GuildPlaylist, GuildPlaylistItem
from discord.serializers import GuildPlaylistSerializer
from youtube.services import YouTubeService
from youtube.models import YoutubeVideo


class GuildPlaylistView(APIView):
    authentication_classes = []
    permission_classes = [IsInternalService]

    def get(self, request, guild_id: str):
        queue = GuildPlaylist.objects.get_playlist(guild_id)
        return Response(GuildPlaylistSerializer(queue).data)

    def delete(self, request, guild_id: str):
        GuildPlaylist.objects.clear(guild_id)
        queue = GuildPlaylist.objects.get_playlist(guild_id)
        return Response(GuildPlaylistSerializer(queue).data)


class GuildPlaylistAddSongView(APIView):
    authentication_classes = []
    permission_classes = [IsInternalService]

    def patch(self, request, guild_id: str):
        youtube_id = request.data.get("youtube_id")
        if not youtube_id:
            return Response({"error": "youtube_id required"}, status=400)

        discord_id = request.data.get("discord_id")
        if not discord_id:
            return Response({"error": "discord_id required"}, status=400)

        try:
            added_by = DiscordUser.objects.get(discord_id=discord_id)
        except DiscordUser.DoesNotExist:
            return Response({"error": "User has not authenticated with the web app"}, status=403)

        try:
            GuildPlaylist.objects.add_item(guild_id, youtube_id, added_by=added_by)
        except YoutubeVideo.DoesNotExist:
            try:
                GuildPlaylist.objects.add_item(guild_id, youtube_id, added_by=added_by, fetch=True)
            except Exception as e:
                return Response({"error": f"Failed to fetch video from YouTube: {str(e)}"}, status=502)

        queue = GuildPlaylist.objects.get_playlist(guild_id)
        return Response(GuildPlaylistSerializer(queue).data, status=201)


class GuildPlaylistRemoveSongView(APIView):
    authentication_classes = []
    permission_classes = [IsInternalService]

    def patch(self, request, guild_id: str):
        item_id = request.data.get("item_id")
        if not item_id:
            return Response({"error": "item_id required"}, status=400)

        try:
            GuildPlaylist.objects.remove_item(guild_id, item_id)
        except GuildPlaylistItem.DoesNotExist:
            return Response({"error": "Item not found"}, status=404)

        queue = GuildPlaylist.objects.get_playlist(guild_id)
        return Response(GuildPlaylistSerializer(queue).data)


class GuildPlaylistNextView(APIView):
    authentication_classes = []
    permission_classes = [IsInternalService]

    def patch(self, request, guild_id: str):
        item_id = request.data.get("item_id")

        if item_id:
            try:
                playlist_item = GuildPlaylistItem.objects.get(id=item_id, playlist__guild__guild_id=guild_id)
            except GuildPlaylistItem.DoesNotExist:
                return Response({"error": f"Item {item_id} not found"}, status=404)
            GuildPlaylist.objects.next_item(guild_id, playlist_item=playlist_item)
        else:
            GuildPlaylist.objects.next_item(guild_id)

        queue = GuildPlaylist.objects.get_playlist(guild_id)
        return Response(GuildPlaylistSerializer(queue).data)


class GuildPlaylistPlayNowView(APIView):
    authentication_classes = []
    permission_classes = [IsInternalService]

    def patch(self, request, guild_id: str):
        item_id = request.data.get("item_id")
        video_id = request.data.get("video_id")
        discord_id = request.data.get("discord_id")

        if not discord_id:
            return Response({"error": "discord_id is required"}, status=400)
        if not item_id and not video_id:
            return Response({"error": "either item_id or video_id is required"}, status=400)

        try:
            discord_user = DiscordUser.objects.get(discord_id=discord_id)
        except DiscordUser.DoesNotExist:
            return Response({"error": f"DiscordUser {discord_id} not found"}, status=404)

        if item_id:
            try:
                item = GuildPlaylistItem.objects.get(id=item_id, playlist__guild__guild_id=guild_id)
            except GuildPlaylistItem.DoesNotExist:
                return Response({"error": f"Item {item_id} not found in playlist"}, status=404)
            GuildPlaylist.objects.next_item(guild_id, playlist_item=item)
        else:
            video = YouTubeService.get_or_fetch(video_id)
            GuildPlaylist.objects.next_item_as_video(guild_id, video=video, added_by=discord_user)

        queue = GuildPlaylist.objects.get_playlist(guild_id)
        return Response(GuildPlaylistSerializer(queue).data)


class GuildPlaylistPrevView(APIView):
    authentication_classes = []
    permission_classes = [IsInternalService]

    def patch(self, request, guild_id: str):
        GuildPlaylist.objects.prev_item(guild_id)
        queue = GuildPlaylist.objects.get_playlist(guild_id)
        return Response(GuildPlaylistSerializer(queue).data)


class GuildPlaylistReorderView(APIView):
    authentication_classes = []
    permission_classes = [IsInternalService]

    def patch(self, request, guild_id: str):
        item_ids = request.data.get("order")
        if not item_ids or not isinstance(item_ids, list):
            return Response({"error": "order must be a list of item IDs"}, status=400)

        try:
            GuildPlaylist.objects.reorder_items(guild_id, item_ids)
        except ValueError as e:
            return Response({"error": str(e)}, status=400)

        queue = GuildPlaylist.objects.get_playlist(guild_id)
        return Response(GuildPlaylistSerializer(queue).data)
