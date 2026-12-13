import win32com.client
import re
from config.settings import SUPPORT_EMAILS

def normalize_email_field(field):
    """To/CC alanını email adreslerine ayır ve temizle"""
    if not field:
        return []
    emails = re.findall(r'[\w\.-]+@[\w\.-]+', field)
    return [e.lower() for e in emails]


def get_recipients_emails_by_type(msg, recipient_type):
    """
    recipient_type: 1=TO, 2=CC, 3=BCC
    """
    emails = []
    try:
        for r in msg.Recipients:
            if r.Type == recipient_type:  # 1=TO, 2=CC
                address = getattr(r, "Address", None) or ""
                if address:
                    emails.append(address.lower())
    except Exception:
        pass
    return emails

def get_unread_emails(limit=5):
    outlook = win32com.client.Dispatch("Outlook.Application").GetNamespace("MAPI")
    inbox = outlook.GetDefaultFolder(6)
    messages = inbox.Items
    messages.Sort("[ReceivedTime]", True)

    unread_messages = [msg for msg in messages if msg.UnRead]
    filtered_emails = []

    for msg in unread_messages:
        sender = str(getattr(msg, "SenderEmailAddress", "") or "").lower()

        # TO ve CC'yi Recipients üzerinden al
        to_field = get_recipients_emails_by_type(msg, 1)  # TO
        cc_field = get_recipients_emails_by_type(msg, 2)  # CC

        #print("Checking email:")
        #print(f" -> Sender: {sender}")
        #print(f" -> TO: {', '.join(to_field) if to_field else '(empty)'}")
        #print(f" -> CC: {', '.join(cc_field) if cc_field else '(empty)'}")
        #print(f" -> Subject: {msg.Subject}")

        if "jira@" in sender:
            #print(" -> Skipping because sender is Jira")
            continue

        if any(sup.lower() in to_field for sup in SUPPORT_EMAILS) or \
           any(sup.lower() in cc_field for sup in SUPPORT_EMAILS):
            #print(" -> Matches SUPPORT_EMAILS filter")
            filtered_emails.append({
                "sender": sender,
                "to": to_field,
                "cc": cc_field,
                "subject": str(msg.Subject or ""),
                "body": str(getattr(msg, "Body", "") or ""),

                # 🔴 İLERİDE REPLY İÇİN
                "message_id": getattr(msg, "InternetMessageID", ""),
                "conversation_id": getattr(msg, "ConversationID", "")
            })
        else:
            #print(" -> Skipped, TO/CC do not match support emails")
            continue

        if len(filtered_emails) >= limit:
            break

    print(f"Filtered emails count: {len(filtered_emails)}")
    return filtered_emails
