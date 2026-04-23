from rest_framework.permissions import BasePermission
from discord.models import DiscordGuild, DiscordUser, MusicPermission


class IsGuildOwner(BasePermission):
    """Checks that the authenticated user is the owner of the guild specified in the URL."""

    message = "You must be the guild owner to perform this action."

    def has_permission(self, request, view):
        guild_id = view.kwargs.get("guild_id") or view.kwargs.get("pk")
        if not guild_id:
            return False

        try:
            discord_user = DiscordUser.objects.get(user=request.user)
            guild = DiscordGuild.objects.get(guild_id=guild_id)
            return guild.owner_id == discord_user.discord_id
        except (DiscordUser.DoesNotExist, DiscordGuild.DoesNotExist) as e:
            return False


# implement this later
# def HasMusicPermission(*required_perms: MusicPermission) -> type[BasePermission]:
#     """
#     Factory that returns a permission class checking the user's role has
#     all specified MusicPermission flags. Guild owners bypass the check.

#     Usage:
#         permission_classes = [IsAuthenticated, HasMusicPermission(MusicPermission.SKIP)]
#         permission_classes = [IsAuthenticated, HasMusicPermission(MusicPermission.SKIP, MusicPermission.SEEK)]
#     """
#     combined = MusicPermission.NONE
#     for perm in required_perms:
#         combined |= perm

#     class _HasMusicPermission(BasePermission):
#         message = "You do not have the required permissions for this action."
#         _required: MusicPermission = combined

#         def has_permission(self, request, view):
#             guild_id = view.kwargs.get("guild_id")
#             if not guild_id:
#                 return False

#             try:
#                 discord_user = DiscordUser.objects.get(user=request.user)
#                 guild = DiscordGuild.objects.get(guild_id=guild_id)
#             except (DiscordUser.DoesNotExist, DiscordGuild.DoesNotExist):
#                 return False

#             # Guild owner has all permissions
#             if guild.owner_id == discord_user.discord_id:
#                 return True

#             # Check role-based permissions — user passes if ANY of their roles grants all required perms
#             user_roles = set(discord_user.role_ids or [])  # adjust to however you store user roles
#             role_perms = DiscordGuildRolePermissions.objects.filter(
#                 guild=guild,
#                 role_id__in=user_roles,
#             )
#             for role in role_perms:
#                 if MusicPermission(role.permissions) & self._required == self._required:
#                     return True

#             return False

#     _HasMusicPermission.__name__ = f"HasMusicPermission({combined!r})"
#     return _HasMusicPermission
