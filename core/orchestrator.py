from agents.classifier_agent import classify_email
from utils.supportbot_prompt_builder import build_supportbot_prompt
from services.supportbot_client import ask_supportbot
from agents.response_writer_agent import write_customer_response
from services.email_listener import get_unread_emails
from services.email_sender import send_reply


# ----------------------------
# HARD FILTERS (PRE-CHECK)
# ----------------------------
def is_internal_or_system_email(email: dict) -> bool:
    subject = email.get("subject", "").lower()
    body = email.get("body", "").lower()
    sender = email.get("sender", "").lower()

    internal_keywords = [
        "jira",
        "added a comment",
        "view work item",
        "atlassian",
        "notification",
        "do not reply",
        "reply in jira",
        "ticket",
        "proj-"
    ]

    internal_domains = [
        "@example.com",
        "@atlassian.net",
        "@example.com"
    ]

    if any(keyword in subject or keyword in body for keyword in internal_keywords):
        return True

    if any(domain in sender for domain in internal_domains):
        return True

    return False


# ----------------------------
# ORCHESTRATOR CORE
# ----------------------------
def run_orchestrator(email: dict):
    print("\n=== ORCHESTRATOR START ===")

    print(f"📩 From: {email.get('sender')}")
    print(f"📌 Subject: {email.get('subject')}")

    # 0️⃣ Hard filter
    if is_internal_or_system_email(email):
        print("🚫 Internal / system email detected. Skipping.")
        print("=== ORCHESTRATOR END ===")
        return

    # 1️⃣ Classify email
    classification = classify_email(
        sender=email.get("sender"),
        to=email.get("to", []),
        cc=email.get("cc", []),
        subject=email.get("subject"),
        body=email.get("body")
    )

    print("\n🧠 Classifier Output:")
    print(classification)
    print("\n-------------------------")

    # 2️⃣ Validate classifier response
    if not classification.get("is_customer_technical_question"):
        print("ℹ️ Not a customer technical question. No action taken.")
        print("=== ORCHESTRATOR END ===")
        return

    confidence = classification.get("confidence", 0.0)
    if confidence < 0.75:
        print(f"⚠️ Low confidence ({confidence}). Manual review recommended.")
        print("=== ORCHESTRATOR END ===")
        return

    # 3️⃣ Build SupportBot prompt
    supportbot_prompt = build_supportbot_prompt(
        classification=classification,
        original_email_body=email.get("body")
    )

    print("\n🧾 Generated SupportBot Prompt:")
    print(supportbot_prompt)
    print("\n🔁 Sending question to SupportBot...")

    # 4️⃣ Ask SupportBot
    supportbot_response = ask_supportbot(supportbot_prompt)

    print("\n🧠 SupportBot Response:")
    print(supportbot_response)

    # 5️⃣ Write customer-facing email
    print("\n✍️ Writing customer-facing response...")
    customer_email_response = write_customer_response(
        classification=classification,
        supportbot_response=supportbot_response
    )

    print("\n📨 Final Customer Email:")
    print(customer_email_response)

    # 6️⃣ SEND EMAIL ✅
    print("\n📤 Sending email via Outlook...")
    send_reply(
        original_email=email,
        reply_body=customer_email_response
    )

    print("=== ORCHESTRATOR END ===")

# ----------------------------
# STANDALONE RUN
# ----------------------------
if __name__ == "__main__":
    emails = get_unread_emails(limit=5)
    print(f"\n📬 Filtered emails count: {len(emails)}")

    for email in emails:
        run_orchestrator(email)
