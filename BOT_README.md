# Telegram Bot

This is a simple Telegram bot created in Python using the python-telegram-bot library.

## Setup Instructions

1. **Get a Bot Token**
   - Open Telegram and search for [@BotFather](https://t.me/BotFather)
   - Start a chat with @BotFather and use the `/newbot` command
   - Follow the instructions to create your bot
   - Copy the token provided by @BotFather

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure the Bot**
   - Copy `.env.example` to `.env`:
     ```bash
     cp .env.example .env
     ```
   - Edit the `.env` file and replace `your_actual_token_here` with your actual bot token

4. **Run the Bot**
   ```bash
   python telegram_bot.py
   ```

## Features

- `/start` - Welcome message
- `/help` - Help information
- Echo functionality - repeats back user messages

## Customization

To customize the bot's behavior, modify the functions in `telegram_bot.py`:
- `start()` - Handles /start command
- `help_command()` - Handles /help command
- `echo()` - Handles text messages

## Important Notes

- Keep your bot token secure and never share it publicly
- The bot runs locally and needs to stay running to respond to messages
- For production deployment, consider using webhook mode instead of polling