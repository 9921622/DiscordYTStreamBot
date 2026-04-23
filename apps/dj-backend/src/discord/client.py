import requests
from urllib.parse import urlencode

from django.conf import settings

from .schemas import DiscordUserSchema, GuildSchema, GuildRoleSchema, UserGuildSchema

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

    def get_guilds(self) -> list[UserGuildSchema]:
        """GET /users/@me/guilds"""
        return [UserGuildSchema.model_validate(g) for g in self._get("/users/@me/guilds")]


class DiscordBotClient:
    """Wrapper around the Discord API using the bot token.
    Used for endpoints that require bot authentication rather than a user bearer token.
    """

    DISCORD_API_BASE = "https://discord.com/api/v10"

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(
            {
                "Authorization": f"Bot {settings.DISCORD_BOT_TOKEN}",
                "Content-Type": "application/json",
                "User-Agent": "DiscordBot (https://github.com/yourrepo/yourapp, 1.0.0)",
            }
        )

    def _get(self, endpoint: str) -> dict | list:
        response = self.session.get(f"{self.DISCORD_API_BASE}{endpoint}")
        response.raise_for_status()
        return response.json()

    def get_guild(self, guild_id: str) -> GuildSchema:
        """GET /guilds/{guild_id}"""
        return GuildSchema.model_validate(self._get(f"/guilds/{guild_id}"))

    def get_guilds(self) -> list[UserGuildSchema]:
        """GET /users/@me/guilds"""
        return [UserGuildSchema.model_validate(g) for g in self._get("/users/@me/guilds")]

    def get_guild_roles(self, guild_id: str) -> list[GuildRoleSchema]:
        """
        https://docs.discord.com/developers/resources/guild#get-guild-roles
        GET /guilds/{guild_id}/roles
        """
        return [GuildRoleSchema.model_validate(r) for r in self._get(f"/guilds/{guild_id}/roles")]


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
