from rest_framework import serializers
from discord.models import DiscordUser, DiscordGuild, GuildPlaylist, GuildPlaylistItem, DiscordGuildRolePermissions
from discord.models import MusicPermission
from youtube.serializers import YoutubeVideoSerializer


class DiscordUserSerializer(serializers.ModelSerializer):
    avatar_url = serializers.SerializerMethodField()

    class Meta:
        model = DiscordUser
        fields = ["discord_id", "global_name", "avatar_url"]

    def get_avatar_url(self, obj):
        return obj.get_avatar_uri()


class DiscordGuildSerializer(serializers.ModelSerializer):
    class Meta:
        model = DiscordGuild
        fields = ["guild_id", "name", "owner_id"]


class DiscordGuildRolePermissionsSerializer(serializers.ModelSerializer):
    permissions_flags = serializers.SerializerMethodField()

    class Meta:
        model = DiscordGuildRolePermissions
        fields = ["id", "guild", "role_id", "permissions", "permissions_flags"]

    def get_permissions_flags(self, obj) -> list[str]:
        """Returns the active permission names as a list of strings."""
        flag = MusicPermission(obj.permissions)
        return [
            p.name
            for p in MusicPermission
            if p in flag and p not in (MusicPermission.NONE, MusicPermission.DJ, MusicPermission.LISTENER)
        ]


class GuildPlaylistItemSerializer(serializers.ModelSerializer):
    video = YoutubeVideoSerializer(read_only=True)
    added_by = DiscordUserSerializer(read_only=True)

    class Meta:
        model = GuildPlaylistItem
        fields = ["id", "video", "order", "added_by", "added_at"]


class GuildPlaylistSerializer(serializers.ModelSerializer):
    items = GuildPlaylistItemSerializer(many=True, read_only=True)
    current_item = GuildPlaylistItemSerializer(read_only=True)

    class Meta:
        model = GuildPlaylist
        fields = ["id", "guild", "current_item", "items", "created_at", "updated_at"]
