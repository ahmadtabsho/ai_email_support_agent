import os

# Mail settings
SUPPORT_EMAILS = [
    "support@example.com",
]

# OpenAI
OPENAI_MODEL = "gpt-4o-mini"
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")


# SupportBot
SUPPORTBOT_URL = "https://support.example.com/helpdesk"

# Safety
MAX_EMAIL_BODY_CHARS = 4000

SAFE_REPLY_MODE = True          # test adresine mi gitsin
TEST_REPLY_EMAIL = "you@example.com"

ENABLE_THREAD_REPLY = False    # 🔴 ŞİMDİLİK KAPALI



