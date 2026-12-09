// Discord Server Builder
// Creates roles, categories and channels on a Discord server from one JSON file.
// Usage: node index.js [config.json] [--dry-run]

require('dotenv').config();
const fs = require('fs');
const { Client, Events, GatewayIntentBits, ChannelType, PermissionsBitField } = require('discord.js');

const CHANNEL_TYPES = {
  text: ChannelType.GuildText,
  voice: ChannelType.GuildVoice,
  announcement: ChannelType.GuildAnnouncement,
  stage: ChannelType.GuildStageVoice,
  forum: ChannelType.GuildForum,
};
const HAS_TOPIC = new Set([ChannelType.GuildText, ChannelType.GuildAnnouncement, ChannelType.GuildForum]);
const KEEPS_NAME = new Set([ChannelType.GuildVoice, ChannelType.GuildStageVoice, ChannelType.GuildCategory]);
const { ViewChannel, SendMessages } = PermissionsBitField.Flags;

// Discord turns "General Chat" into "general-chat" for text channels.
function sameName(existing, wanted, type) {
  if (KEEPS_NAME.has(type)) return existing === wanted;
  return existing === wanted.toLowerCase().replace(/\s+/g, '-');
}

function validate(config) {
  if (!config || typeof config !== 'object' || Array.isArray(config)) return ['The config must be a JSON object.'];
  const roles = config.roles || [];
  const categories = config.categories || [];
  if (!Array.isArray(roles) || !Array.isArray(categories)) return ['"roles" and "categories" must be lists.'];

  const errors = [];
  const roleNames = new Set(roles.map((r) => r.name));
  roles.forEach((r, i) => {
    if (!r.name) errors.push(`roles[${i}] needs a "name".`);
    if (r.color && !/^#?[0-9a-fA-F]{6}$/.test(r.color)) errors.push(`Role "${r.name}": color must look like #5865F2.`);
    (r.permissions || []).forEach((p) => {
      if (!(p in PermissionsBitField.Flags)) errors.push(`Role "${r.name}": unknown permission "${p}".`);
    });
  });
  categories.forEach((c, i) => {
    if (!c.name) errors.push(`categories[${i}] needs a "name".`);
    (c.roles || []).forEach((name) => {
      if (!roleNames.has(name)) errors.push(`Category "${c.name}": role "${name}" is not listed in "roles".`);
    });
    (c.channels || []).forEach((ch, j) => {
      if (!ch.name) errors.push(`Category "${c.name}": channels[${j}] needs a "name".`);
      if (ch.type && !(ch.type in CHANNEL_TYPES)) {
        errors.push(`Channel "${ch.name}": unknown type "${ch.type}" (use ${Object.keys(CHANNEL_TYPES).join(', ')}).`);
      }
    });
  });
  return errors;
}

function printPlan(config) {
  console.log('Plan (dry run, nothing is changed):');
  for (const r of config.roles || []) console.log(`  role      ${r.name}`);
  for (const c of config.categories || []) {
    console.log(`  category  ${c.name}${c.private ? ' (private: ' + (c.roles || []).join(', ') + ')' : ''}`);
    for (const ch of c.channels || []) {
      console.log(`    ${(ch.type || 'text').padEnd(12)} ${ch.name}${ch.readOnly ? ' (read-only)' : ''}`);
    }
  }
}

async function build(guild, config) {
  await guild.roles.fetch();
  const roleIds = new Map();
  for (const r of config.roles || []) {
    let role = guild.roles.cache.find((x) => x.name === r.name);
    if (role) {
      console.log(`= role ${r.name} (already exists, skipped)`);
    } else {
      role = await guild.roles.create({
        name: r.name,
        color: r.color ? parseInt(r.color.replace('#', ''), 16) : undefined,
        hoist: Boolean(r.hoist),
        mentionable: Boolean(r.mentionable),
        permissions: (r.permissions || []).map((p) => PermissionsBitField.Flags[p]),
      });
      console.log(`+ role ${r.name}`);
    }
    roleIds.set(r.name, role.id);
  }

  await guild.channels.fetch();
  const everyone = guild.roles.everyone.id;
  for (const c of config.categories || []) {
    const overwrites = [];
    if (c.private) {
      overwrites.push({ id: everyone, deny: [ViewChannel] });
      for (const name of c.roles || []) overwrites.push({ id: roleIds.get(name), allow: [ViewChannel] });
    }

    let category = guild.channels.cache.find(
      (x) => x.type === ChannelType.GuildCategory && sameName(x.name, c.name, ChannelType.GuildCategory),
    );
    if (category) {
      console.log(`= category ${c.name} (already exists, skipped)`);
    } else {
      category = await guild.channels.create({ name: c.name, type: ChannelType.GuildCategory, permissionOverwrites: overwrites });
      console.log(`+ category ${c.name}`);
    }

    for (const ch of c.channels || []) {
      const type = CHANNEL_TYPES[ch.type || 'text'];
      const exists = guild.channels.cache.find((x) => x.parentId === category.id && sameName(x.name, ch.name, type));
      if (exists) {
        console.log(`  = ${ch.name} (already exists, skipped)`);
        continue;
      }
      const chOverwrites = overwrites.map((o) => ({ ...o, deny: [...(o.deny || [])] }));
      if (ch.readOnly) {
        const ev = chOverwrites.find((o) => o.id === everyone);
        if (ev) ev.deny.push(SendMessages);
        else chOverwrites.push({ id: everyone, deny: [SendMessages] });
      }
      await guild.channels.create({
        name: ch.name,
        type,
        parent: category.id,
        topic: HAS_TOPIC.has(type) ? ch.topic : undefined,
        permissionOverwrites: chOverwrites,
      });
      console.log(`  + ${ch.name}`);
    }
  }
}

async function main() {
  const args = process.argv.slice(2);
  const dryRun = args.includes('--dry-run');
  const configPath = args.find((a) => !a.startsWith('--')) || 'server.json';

  let config;
  try {
    config = JSON.parse(fs.readFileSync(configPath, 'utf8'));
  } catch (err) {
    console.error(`Could not read ${configPath}: ${err.message}`);
    process.exit(1);
  }

  const errors = validate(config);
  if (errors.length) {
    console.error('Your config has problems:\n- ' + errors.join('\n- '));
    process.exit(1);
  }
  if (dryRun) return printPlan(config);

  const { DISCORD_TOKEN, GUILD_ID } = process.env;
  if (!DISCORD_TOKEN || !GUILD_ID) {
    console.error('Set DISCORD_TOKEN and GUILD_ID in a .env file (see .env.example).');
    process.exit(1);
  }

  const client = new Client({ intents: [GatewayIntentBits.Guilds] });
  client.once(Events.ClientReady, async () => {
    try {
      const guild = await client.guilds.fetch(GUILD_ID);
      console.log(`Building "${guild.name}"...`);
      await build(guild, config);
      console.log('Done.');
    } catch (err) {
      console.error('Build failed:', err.message);
      process.exitCode = 1;
    } finally {
      client.destroy();
    }
  });
  await client.login(DISCORD_TOKEN);
}

if (require.main === module) main();

module.exports = { validate, sameName };
