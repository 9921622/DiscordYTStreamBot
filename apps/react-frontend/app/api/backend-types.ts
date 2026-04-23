import type { YoutubeVideo } from "./youtube/youtube-types";


export interface WSResponse {
    type: string;
    success: boolean;
    data?: Record<string, any>;
    error?: { message: string; detail?: Record<string, any> };
}

/* Should match the schemas in serializers. so this actually represents data from the db */
export interface DiscordUser {
    discord_id : string;
    username : string;
    global_name : string;
    avatar_url : string;
}
export interface DiscordGuildPlaylistItem {
    id: number
    video: YoutubeVideo
    order: number
    added_by: DiscordUser | null
    added_at: string
}

export interface DiscordGuildPlaylist {
    id: number
    guild: string
    current_item : DiscordGuildPlaylistItem
    items: DiscordGuildPlaylistItem[]
    created_at: string
    updated_at: string
}

/* Should match the schemas in discord.schema.py. so this actually represents data from the client / Official DiscordAPI */

export interface RoleColors {
    primary_color: number;
    secondary_color: number | null;
    tertiary_color: number | null;
}

export interface DiscordGuildRole {
    id: string;
    name: string;
    colors: RoleColors;
}

export interface DiscordGuild {
    id: string;
    name: string;
}
