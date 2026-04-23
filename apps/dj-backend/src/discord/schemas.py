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


class RoleColorsSchema(DiscordModel):
    primary_color: int
    secondary_color: int | None = None
    tertiary_color: int | None = None


class GuildRoleSchema(DiscordModel):
    """Returned by GET /guilds/{guild_id}/roles"""

    id: str
    name: str
    colors: RoleColorsSchema


class GuildSchema(DiscordModel):
    """Returned by GET /guilds/{guild_id}"""

    id: str
    name: str
    owner_id: str


class UserGuildSchema(DiscordModel):
    """Returned by GET /users/@me/guilds"""

    id: str
    name: str
    owner: bool
