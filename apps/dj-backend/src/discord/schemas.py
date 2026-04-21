from __future__ import annotations
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict

"""
    Set of Pydantic models representing Discord API responses. These are used for validating and parsing data returned by the DiscordAPIClient.
    used by discord.client.DiscordAPIClient to parse responses from the Discord API into structured objects.
"""


class DiscordModel(BaseModel):
    """Base for all Discord models. Ignores unknown fields so new
    API fields don't break validation."""

    model_config = ConfigDict(extra="ignore")


class DiscordUserSchema(DiscordModel):
    """Returned by GET /users/@me.
    Requires the `identify` scope. Fields marked optional are not
    guaranteed depending on which scopes are granted."""

    id: str
    username: str
    discriminator: str  # "0" for migrated users
    global_name: str | None = None  # display name, replaces discriminator
    avatar: str | None = None  # hash — pass to CDN helper
    banner: str | None = None
    public_flags: int | None = None


class PartialGuildSchema(DiscordModel):
    """Partial guild object returned by GET /users/@me/guilds.
    NOT the same as a full Guild — many fields are absent.
    Requires the `guilds` scope."""

    id: str
    name: str
    icon: str | None = None
    banner: str | None = None
    owner: bool | None = None  # only present on this endpoint
    permissions: str | None = None  # only present on this endpoint
    features: list[str] = []

    # only present if request used with_counts=true
    approximate_member_count: int | None = None
    approximate_presence_count: int | None = None


class GuildMemberSchema(DiscordModel):
    """Returned by GET /users/@me/guilds/{guild_id}/member.
    Requires the `guilds.members.read` scope."""

    user: DiscordUser | None = None  # absent in some gateway events
    nick: str | None = None
    avatar: str | None = None  # guild-specific avatar hash
    roles: list[str] = []  # list of role snowflake IDs
    joined_at: datetime | None = None
    premium_since: datetime | None = None
    deaf: bool = False
    mute: bool = False
    flags: int = 0
    pending: bool | None = None
    communication_disabled_until: datetime | None = None

    @property
    def display_name(self) -> str:
        """Resolves nick → global_name → username, matching Discord's priority."""
        if self.nick:
            return self.nick
        if self.user:
            return self.user.global_name or self.user.username
        return ""

    @property
    def effective_avatar_hash(self) -> str | None:
        """Guild avatar takes priority over user avatar."""
        return self.avatar or (self.user.avatar if self.user else None)

    @property
    def effective_avatar_id(self) -> str | None:
        """The ID to pass to the CDN helper alongside effective_avatar_hash."""
        return self.user.id if self.user else None
