import axios from "axios";
import type { DiscordUser, DiscordGuild, DiscordGuildRole } from "./backend-types";


class DiscordAPI {
  private baseURL: string;

  constructor(baseURL: string) {
    this.baseURL = baseURL;
  }

  private get authHeader() {
    return { Authorization: `Bearer ${localStorage.getItem("access")}` };
  }

  oauth2URI() {
    return `${this.baseURL}/oauth`;
  }

  async get_voice_channel_id(): Promise<string> {
    const response = await axios.get<{ voice_channel_id: string }>(
      `${this.baseURL}/get-voice-channel`,
      { headers: this.authHeader }
    );
    return response.data.voice_channel_id;
  }

  async get_user(): Promise<DiscordUser> {
    const response = await axios.get<DiscordUser>(`${this.baseURL}/profile`, {
      headers: this.authHeader,
    });
    return response.data;
  }

  async get_guilds(): Promise<DiscordGuild[]> {
    const response = await axios.get<DiscordGuild[]>(`${this.baseURL}/guilds/`, {
      headers: this.authHeader,
    });
    return response.data;
  }

  async is_guild_owner(guildId: string): Promise<boolean> {
    const response = await axios.get<{ is_owner: boolean }>(
      `${this.baseURL}/guilds/${guildId}/is-owner/`,
      { headers: this.authHeader }
    );
    return response.data.is_owner;
  }

  async has_guild_permission(guildId: string, permission: number): Promise<boolean> {
    const response = await axios.get<{ has_permission: boolean }>(
      `${this.baseURL}/guilds/${guildId}/has-permission/`,
      { headers: this.authHeader, params: { permission } }
    );
    return response.data.has_permission;
  }

  async get_guild_roles(guildId: string): Promise<DiscordGuildRole[]> {
    const response = await axios.get<DiscordGuildRole[]>(`${this.baseURL}/guilds/${guildId}/roles/`, {
      headers: this.authHeader,
    });
    return response.data;
  }
}

class BackendAPI {
  public discord: DiscordAPI

  constructor() {
    const baseURL = `${import.meta.env.VITE_API_URL}`
    this.discord = new DiscordAPI(`${baseURL}/discord`)
  }

  refresh_token_uri() {
    return `${import.meta.env.VITE_API_URL}/token/refresh/`
  }
}

export const backendAPI = new BackendAPI();
