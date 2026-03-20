import os

# Copy this file to config.py and fill in your credentials
class Config:
    PEXELS_API_KEY = "your_pexels_api_key"
    TELEGRAM_BOT_TOKEN = "your_telegram_bot_token"
    TELEGRAM_CHAT_ID = "your_telegram_chat_id"
    YOUTUBE_CLIENT_SECRET_FILE = r"path\to\your\client_secret.json"

    # X (Twitter) API Credentials
    X_API_KEY = "your_x_api_key"
    X_API_KEY_SECRET = "your_x_api_key_secret"
    X_ACCESS_TOKEN = "your_x_access_token"
    X_ACCESS_TOKEN_SECRET = "your_x_access_token_secret"
    X_BEARER_TOKEN = "your_x_bearer_token"

    # Gemini API Key (https://aistudio.google.com/)
    GEMINI_API_KEY = "your_gemini_api_key"

    # Instagram Credentials (optional - not used in main workflow)
    INSTAGRAM_USERNAME = os.environ.get("INSTAGRAM_USERNAME", "your_username")
    INSTAGRAM_PASSWORD = os.environ.get("INSTAGRAM_PASSWORD", "your_password")
