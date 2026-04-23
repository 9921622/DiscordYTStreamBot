import { useState, useEffect, useRef } from "react";
import { Shield, Music, ChevronDown, ChevronUp } from "lucide-react";
import { backendAPI } from "../api/backend-wrapper";
import type { DiscordGuild, DiscordGuildRole } from "../api/backend-types";

const MUSIC_PERMISSIONS = [
    { key: "pause",         label: "Pause / Resume",    description: "Can pause and resume playback" },
    { key: "skip",          label: "Skip",              description: "Can skip to the next track" },
    { key: "seek",          label: "Seek",              description: "Can scrub the progress bar" },
    { key: "queue_add",     label: "Add to queue",      description: "Can add songs to the queue" },
    { key: "queue_remove",  label: "Remove from queue", description: "Can remove songs from the queue" },
    { key: "queue_move",    label: "Reorder queue",     description: "Can drag and reorder queue items" },
    { key: "volume",        label: "Volume control",    description: "Can adjust the playback volume" },
    { key: "clear_queue",   label: "Clear queue",       description: "Can clear the entire queue" },
];

type Permissions = Record<string, Record<string, boolean>>;

function intToHex(color: number): string {
    return `#${color.toString(16).padStart(6, "0")}`;
}

function buildDefaultPermissions(roles: DiscordGuildRole[]): Permissions {
    const defaults: Permissions = {};
    for (const role of roles) {
        defaults[role.id] = {};
        for (const perm of MUSIC_PERMISSIONS) {
            defaults[role.id][perm.key] = false;
        }
    }
    return defaults;
}

function RoleCard({
            role,
            permissions,
            onChange,
        }: {
            role: DiscordGuildRole;
            permissions: Record<string, boolean>;
            onChange: (key: string, value: boolean) => void;
        }) {
    const [open, setOpen] = useState(false);
    const enabledCount = Object.values(permissions).filter(Boolean).length;
    const color = intToHex(role.colors.primary_color);

    return (
        <div className="bg-base-200 border border-base-content/10 rounded-xl overflow-hidden">
            <button
                className="w-full flex items-center justify-between px-5 py-4 hover:bg-base-300/50 transition-colors"
                onClick={() => setOpen(o => !o)}
            >
                <div className="flex items-center gap-3">
                    <div className="w-3 h-3 rounded-full flex-shrink-0" style={{ backgroundColor: color }} />
                    <span className="font-medium text-sm">{role.name}</span>
                    <span className="text-xs text-base-content/40 bg-base-300 px-2 py-0.5 rounded-full">
                        {enabledCount} / {MUSIC_PERMISSIONS.length}
                    </span>
                </div>
                {open ? <ChevronUp size={15} className="text-base-content/40" /> : <ChevronDown size={15} className="text-base-content/40" />}
            </button>

            {open && (
                <div className="border-t border-base-content/10 divide-y divide-base-content/5">
                    {MUSIC_PERMISSIONS.map(perm => (
                        <div key={perm.key} className="flex items-center justify-between px-5 py-3 hover:bg-base-300/30 transition-colors">
                            <div>
                                <p className="text-sm font-medium">{perm.label}</p>
                                <p className="text-xs text-base-content/40 mt-0.5">{perm.description}</p>
                            </div>
                            <input
                                type="checkbox"
                                className="toggle toggle-sm toggle-primary"
                                checked={permissions[perm.key] ?? false}
                                onChange={e => onChange(perm.key, e.target.checked)}
                            />
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
}

export default function Settings() {
    const guildsFetched = useRef(false);
    const [guilds, setGuilds] = useState<DiscordGuild[]>([]);
    const [selectedGuildId, setSelectedGuildId] = useState<string | null>(null);
    const [roles, setRoles] = useState<DiscordGuildRole[]>([]);
    const [permissions, setPermissions] = useState<Permissions>({});
    const [loadingGuilds, setLoadingGuilds] = useState(true);
    const [loadingRoles, setLoadingRoles] = useState(false);

    useEffect(() => {
        /* need to useRef to prevent double call */
        if (guildsFetched.current) return;
        guildsFetched.current = true;

        backendAPI.discord.get_guilds()
            .then((data: DiscordGuild[]) => {
                setGuilds(data);
            })
            .finally(() => setLoadingGuilds(false));
    }, []);

    useEffect(() => {
        if (!selectedGuildId) return;
        setLoadingRoles(true);
        backendAPI.discord.get_guild_roles(selectedGuildId)
            .then((data: DiscordGuildRole[]) => {
                setRoles(data);
                setPermissions(buildDefaultPermissions(data));
            })
            .finally(() => setLoadingRoles(false));
    }, [selectedGuildId]);

    function handlePermissionChange(roleId: string, key: string, value: boolean) {
        setPermissions(prev => ({
            ...prev,
            [roleId]: { ...prev[roleId], [key]: value },
        }));
    }

    return (
        <div className="p-6 max-w-2xl">
            <header className="mb-8">
                <h1 className="text-2xl font-semibold tracking-tight">Settings</h1>
                <p className="text-base-content/40 text-sm mt-0.5">Manage your server and permissions</p>
            </header>

            <section className="mb-8">
                <div className="flex items-center gap-2 mb-3">
                    <Shield size={15} className="text-base-content/50" />
                    <h2 className="text-sm font-medium uppercase tracking-wider text-base-content/50">Server</h2>
                </div>
                <div className="bg-base-200 border border-base-content/10 rounded-xl px-5 py-4">
                    <label className="text-sm text-base-content/60 mb-1.5 block">Active server</label>
                    {loadingGuilds ? (
                        <div className="skeleton h-10 w-full max-w-sm" />
                    ) : (
                        <select
                            className="select select-bordered w-full max-w-sm bg-base-300 border-base-content/10 text-sm"
                            value={selectedGuildId ?? ""}
                            onChange={e => setSelectedGuildId(e.target.value)}
                        >
                            <option value="" disabled>Select a server...</option>
                            {guilds.map(g => (
                                <option key={g.id} value={g.id}>{g.name}</option>
                            ))}
                        </select>
                    )}
                </div>
            </section>

            <section>
                <div className="flex items-center gap-2 mb-3">
                    <Music size={15} className="text-base-content/50" />
                    <h2 className="text-sm font-medium uppercase tracking-wider text-base-content/50">Music permissions</h2>
                </div>
                {loadingRoles ? (
                    <div className="flex flex-col gap-2">
                        {[...Array(3)].map((_, i) => <div key={i} className="skeleton h-14 w-full rounded-xl" />)}
                    </div>
                ) : (
                    <div className="flex flex-col gap-2">
                        {roles.map(role => (
                            <RoleCard
                                key={role.id}
                                role={role}
                                permissions={permissions[role.id] ?? {}}
                                onChange={(key, value) => handlePermissionChange(role.id, key, value)}
                            />
                        ))}
                    </div>
                )}
            </section>
        </div>
    );
}
