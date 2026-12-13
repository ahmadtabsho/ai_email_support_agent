import requests
from config.settings import (
    MS_CLIENT_ID,
    MS_TENANT_ID,
    MS_TEST_REPLY_TO
)

AUTH_URL = f"https://login.microsoftonline.com/{MS_TENANT_ID}/oauth2/v2.0/token"
GRAPH_BASE = "https://graph.microsoft.com/v1.0"


class OutlookClient:
    def __init__(self, access_token):
        self.headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }

    def fetch_unread_emails(self):
        url = f"{GRAPH_BASE}/me/mailFolders/Inbox/messages?$filter=isRead eq false"
        r = requests.get(url, headers=self.headers)
        r.raise_for_status()
        return r.json()["value"]

    def prepare_reply(self, email, body):
        """
        ❗ ŞİMDİLİK SADECE TEST MAİLİNE GÖNDERİR
        """
        original_to = email["toRecipients"]
        original_cc = email["ccRecipients"]

        print("📝 Reply-All would go to:")
        print("TO:", original_to)
        print("CC:", original_cc)

        reply_payload = {
            "message": {
                "subject": f"RE: {email['subject']}",
                "body": {
                    "contentType": "HTML",
                    "content": body
                },
                "toRecipients": [
                    {
                        "emailAddress": {
                            "address": MS_TEST_REPLY_TO
                        }
                    }
                ]
            },
            "saveToSentItems": False
        }

        return reply_payload
