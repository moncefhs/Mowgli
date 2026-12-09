# Discord Server Builder

Set up a complete Discord server in seconds: roles, categories, channels and permissions, all from one JSON file.

I built this after setting up a paid community server by hand and realizing every new server needs the same work. Write your layout once, run one command, done.

## Features

- Creates roles with colors, permissions and "show separately" (hoist)
- Creates categories and text, voice, announcement, stage and forum channels
- Private categories visible only to the roles you choose
- Read-only channels (for rules, welcome, announcements)
- Safe to run again: anything that already exists is skipped
- `--dry-run` shows the plan without touching your server
- Checks your config and explains mistakes in plain English

## Quick start

1. Install [Node.js](https://nodejs.org) 18 or newer.
2. Create a bot at the [Discord Developer Portal](https://discord.com/developers/applications), copy its token, and invite it to your server with the **Manage Roles** and **Manage Channels** permissions.
3. Install and configure:

```bash
git clone https://github.com/YOUR-USERNAME/mowgli.git
cd mowgli/tools/discord-server-builder
npm install
cp .env.example .env              # then put your token and server ID in .env
cp server.example.json server.json  # then edit it to your liking
```

4. Preview, then build:

```bash
node index.js server.json --dry-run
node index.js server.json
```

## Config format

```json
{
  "roles": [
    { "name": "Admin", "color": "#E74C3C", "hoist": true, "permissions": ["Administrator"] },
    { "name": "Member" }
  ],
  "categories": [
    {
      "name": "INFO",
      "channels": [
        { "name": "rules", "readOnly": true, "topic": "Read me first" },
        { "name": "Lounge", "type": "voice" }
      ]
    },
    { "name": "STAFF", "private": true, "roles": ["Admin"], "channels": [{ "name": "staff-chat" }] }
  ]
}
```

| Field | Where | Meaning |
|---|---|---|
| `name` | role, category, channel | Required. Emojis are fine. |
| `color` | role | Hex color like `#5865F2` |
| `hoist` | role | Show members of this role separately |
| `mentionable` | role | Anyone can @mention the role |
| `permissions` | role | List of [Discord permission names](https://discord.js.org/docs/packages/discord.js/main/PermissionFlagsBits:Variable), e.g. `ManageMessages` |
| `private` | category | Hide from everyone except `roles` |
| `roles` | category | Roles that can see a private category (must be listed in `roles`) |
| `type` | channel | `text` (default), `voice`, `announcement`, `stage`, `forum` |
| `topic` | channel | Channel description (text, announcement, forum) |
| `readOnly` | channel | Members can read but not send messages |

Notes: announcement and stage channels need the server to have Community enabled. The bot's own role must be above the roles it creates or edits.

## Contributing

Issues and pull requests are welcome. Ideas: ready-made templates (gaming, study group, betting picks, creator community), welcome messages, reaction roles.

## License

MIT (see the LICENSE file at the root of this repo)
