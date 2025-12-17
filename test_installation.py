#!/usr/bin/env python3
"""
Test script to verify that the required packages can be imported
"""

try:
    import telegram
    print("✓ python-telegram-bot package is installed correctly")
    
    from telegram import Update
    from telegram.ext import Updater, CommandHandler, MessageHandler, Filters, CallbackContext
    print("✓ Telegram bot modules can be imported successfully")
    
    import dotenv
    print("✓ python-dotenv package is installed correctly")
    
    print("\nAll required packages are installed and can be imported!")
    print("You can now run your Telegram bot with: python telegram_bot.py")

except ImportError as e:
    print(f"✗ Error importing packages: {e}")
    print("Please install the required packages with: pip install -r requirements.txt")