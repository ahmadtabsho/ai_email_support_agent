from services.email_listener import fetch_new_emails
from services.email_sender import send_email
from core.orchestrator import process_email

def main():
    emails = fetch_new_emails()

    for email in emails:
        reply = process_email(email)
        if reply:
            send_email(
                to=email["from"],
                subject="Re: Your support request",
                body=reply
            )

if __name__ == "__main__":
    main()
