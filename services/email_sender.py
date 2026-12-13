# services/email_sender.py

import win32com.client
from config.settings import (
    SAFE_REPLY_MODE,
    TEST_REPLY_EMAIL,
    ENABLE_THREAD_REPLY
)


def send_reply(original_email, reply_body):
    """
    Sends an email response.
    - Default: sends a NEW mail
    - Optional: real reply (thread) when ENABLE_THREAD_REPLY = True
    """

    outlook = win32com.client.Dispatch("Outlook.Application")
    mail = outlook.CreateItem(0)

    real_to = [original_email["sender"]]
    real_cc = original_email.get("cc", [])

    if real_cc is None:
        real_cc = []


    if SAFE_REPLY_MODE:
        to = TEST_REPLY_EMAIL
        cc = ""

        print("📝 REAL REPLY TARGET (LOG ONLY)")
        print("TO:", real_to)
        print("CC:", real_cc)
    else:
        to = ";".join(real_to)
        cc = ";".join(real_cc)

    # 🟢 ŞİMDİLİK YENİ MAIL
    mail.To = to
    mail.CC = cc
    mail.Subject = "RE: " + original_email["subject"]
    mail.Body = reply_body

    # 🔁 GELECEKTE AÇILACAK THREAD MODU
    if ENABLE_THREAD_REPLY:
        try:
            mail.Headers.Add(
                "In-Reply-To", original_email.get("message_id", "")
            )
            mail.Headers.Add(
                "References", original_email.get("references", "")
            )
        except Exception:
            pass

    mail.Send()

    print("📨 Email sent successfully")
