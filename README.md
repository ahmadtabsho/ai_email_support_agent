# AI Email Support Agent

An agent that reads unread support emails in Outlook, decides which ones are real technical questions, gets an answer from the SupportBot chatbot, and sends a professional reply.

## Pipeline

```
Outlook inbox
   → rule-based filter      (skips Jira, internal and no-reply mail)
   → LLM classifier         (technical question? category, summary, confidence)
   → SupportBot chatbot       (driven with Playwright)
   → LLM response writer    (turns the answer into a customer email)
   → Outlook reply
```

Emails classified with less than 0.75 confidence are skipped and flagged for manual review.

## Structure

| Path | Purpose |
|------|---------|
| `core/orchestrator.py` | Runs the full pipeline (entry point) |
| `agents/classifier_agent.py` | Classifies emails and returns JSON |
| `agents/response_writer_agent.py` | Writes the customer reply |
| `services/email_listener.py`, `services/email_sender.py` | Outlook access through `win32com` |
| `services/supportbot_client.py` | Browser automation for SupportBot |
| `services/outlook_client.py`, `services/auth_client.py` | Microsoft Graph alternative (not connected yet) |
| `config/settings.py` | Configuration |

## Setup

Requires **Windows** with the Outlook desktop app signed in.

```bash
pip install -r requirements.txt pywin32 requests
playwright install chromium
python -m core.orchestrator
```

Use `core.orchestrator` as the entry point; `main.py` refers to functions from an earlier version.

## Configuration

Company-specific names and addresses have been replaced with placeholders. Set your own in `config/settings.py`:

| Setting | Meaning |
|---------|---------|
| `SUPPORT_EMAILS` | Only mail sent to these addresses is processed |
| `OPENAI_API_KEY` | Read from the `OPENAI_API_KEY` environment variable |
| `SAFE_REPLY_MODE` | When `True`, replies go only to `TEST_REPLY_EMAIL` and not to customers |

Keep `SAFE_REPLY_MODE = True` until you have checked the replies.
