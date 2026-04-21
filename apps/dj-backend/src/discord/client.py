import requests
from urllib.parse import urlencode

from .schemas import DiscordUserSchema, PartialGuildSchema, GuildMemberSchema

"""
    Client for interacting with the Discord API using a user's access token.
"""


class DiscordOAuthClient:
    OAUTH2_AUTHORIZE_ENDPOINT = "https://discord.com/oauth2/authorize"
    OAUTH2_TOKEN_ENDPOINT = "https://discord.com/api/oauth2/token"
    SCOPES = [
        "identify",
        "guilds",
        "guilds.members.read",
    ]

    @staticmethod
    def build_oauth_url(client_id: str, redirect_uri: str) -> str:
        params = {
            "client_id": client_id,
            "response_type": "code",
            "scope": " ".join(DiscordOAuthClient.SCOPES),
            "redirect_uri": redirect_uri,
        }
        return f"{DiscordOAuthClient.OAUTH2_AUTHORIZE_ENDPOINT}?{urlencode(params)}"

    @staticmethod
    def exchange_code(code: str, client_id: str, client_secret: str, redirect_uri: str) -> dict:
        data = {
            "client_id": client_id,
            "client_secret": client_secret,
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": redirect_uri,
        }
        response = requests.post(
            DiscordOAuthClient.OAUTH2_TOKEN_ENDPOINT,
            data=data,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        response.raise_for_status()
        return response.json()


class DiscordAPIClient:
    """Wrapper around the Discord API using a user's bearer token."""

    DISCORD_API_BASE = "https://discord.com/api/v10"

    def __init__(self, access_token: str):
        self.session = requests.Session()
        self.session.headers.update(
            {
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json",
            }
        )

    def _get(self, endpoint: str) -> dict:
        response = self.session.get(f"{self.DISCORD_API_BASE}{endpoint}")
        response.raise_for_status()
        return response.json()

    def get_current_user(self) -> DiscordUserSchema:
        """GET /users/@me — requires `identify` scope."""
        return DiscordUserSchema.model_validate(self._get("/users/@me"))

    def get_current_user_guilds(self) -> list[PartialGuildSchema]:
        """GET /users/@me/guilds — requires `guilds` scope."""
        return [PartialGuildSchema.model_validate(g) for g in self._get("/users/@me/guilds")]

    def get_current_user_guild_member(self, guild_id: str) -> GuildMemberSchema:
        """GET /users/@me/guilds/{guild_id}/member — requires `guilds.members.read` scope."""
        return GuildMemberSchema.model_validate(self._get(f"/users/@me/guilds/{guild_id}/member"))


class DiscordCDNAPI:
    DISCORD_CDN_BASE = "https://cdn.discordapp.com"

    @staticmethod
    def build_avatar_url(discord_id: str, avatar_hash: str | None, size: int = 128) -> str | None:
        """Constructs the CDN URL for a user's avatar.
        avatars/user_id/user_avatar.png

        https://discord.com/developers/docs/reference#image-formatting
        Returns None if the user has no avatar (use default avatar instead).
        """
        if not avatar_hash:
            return None
        return f"{DiscordCDNAPI.DISCORD_CDN_BASE}/avatars/{discord_id}/{avatar_hash}.png?size={size}"

    @staticmethod
    def build_guild_member_avatar_url(guild_id: str, member: GuildMemberSchema, size: int = 128) -> str | None:
        """Constructs the CDN URL for a member's guild avatar, falling back to their user avatar.
        guild-avatars/guild_id/user_id/member_avatar.png

        https://discord.com/developers/docs/reference#image-formatting
        Returns None if neither avatar is set.
        """
        if not member.user:
            return None
        if member.avatar:
            return f"{DiscordCDNAPI.DISCORD_CDN_BASE}/guilds/{guild_id}/users/{member.user.id}/avatars/{member.avatar}.png?size={size}"
        return DiscordCDNAPI.build_avatar_url(member.user.id, member.user.avatar, size)
