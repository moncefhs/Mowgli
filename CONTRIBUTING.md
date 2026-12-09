# Contributing to Mowgli

Thanks for helping! Everything here is free to use under the MIT license.

## Ways to help

- **New bot templates**: add a prompt file to `bots/` and a row to `bots/README.md`. Use `<ANGLE_BRACKETS>` for anything personal (accounts, links, IDs), never real values.
- **Discord server templates**: add a JSON file to `tools/discord-server-builder/templates/` (for example gaming, study group, creator community) and check it with `node index.js templates/your-file.json --dry-run`.
- **Bug fixes and docs**: typos, clearer steps and fixes are all welcome.

## How

1. Fork the repo and create a branch.
2. Make your change and test it.
3. Open a pull request that says what you changed and why.

Please never commit tokens, passwords or `.env` files.
