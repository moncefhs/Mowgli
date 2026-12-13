# BotStation cloud bot

Makes one animated baby Short and posts it to YouTube through Buffer, three times a day,
using GitHub Actions. It runs on GitHub's computers, so no PC and no AI subscription is needed.

- Schedule and steps: `.github/workflows/botstation-cloud.yml`
- The bot: `botstation-cloud/bots/run_bot.py` (story -> video -> post)
- Stories come from the built-in story maker in `brain.py` (no AI model runs in the cloud).

## Setup (one time)

Add a repository secret named `BUFFER_KEY` with your Buffer API key:
Settings -> Secrets and variables -> Actions -> New repository secret.

Without the secret the bot still makes the video but cannot post it.

## Run it now

Actions tab -> "BotStation cloud bot" -> Run workflow.
