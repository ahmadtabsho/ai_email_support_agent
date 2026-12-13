import requests
import time
from config.settings import MS_CLIENT_ID, MS_TENANT_ID

DEVICE_CODE_URL = f"https://login.microsoftonline.com/{MS_TENANT_ID}/oauth2/v2.0/devicecode"
TOKEN_URL = f"https://login.microsoftonline.com/{MS_TENANT_ID}/oauth2/v2.0/token"

SCOPES = (
    "https://graph.microsoft.com/User.Read "
    "https://graph.microsoft.com/Mail.Read "
    "https://graph.microsoft.com/Mail.Send "
    "offline_access"
)


def get_access_token():
    r = requests.post(
        DEVICE_CODE_URL,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        data={
            "client_id": MS_CLIENT_ID,
            "scope": SCOPES
        }
    )

    # 🔎 DEBUG (çok önemli)
    if r.status_code != 200:
        print("❌ DEVICE CODE ERROR")
        print(r.text)
        r.raise_for_status()

    device_data = r.json()

    print("\n🔐 LOGIN REQUIRED")
    print(device_data["message"])

    while True:
        time.sleep(device_data["interval"])

        token_r = requests.post(
            TOKEN_URL,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            data={
                "grant_type": "urn:ietf:params:oauth:grant-type:device_code",
                "client_id": MS_CLIENT_ID,
                "device_code": device_data["device_code"]
            }
        )

        if token_r.status_code == 200:
            token = token_r.json()
            print("✅ Access token received")
            return token["access_token"]

        if token_r.status_code in (400, 401):
            continue

        token_r.raise_for_status()
