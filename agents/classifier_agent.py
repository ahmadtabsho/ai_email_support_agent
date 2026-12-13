import json
import re
from typing import Dict, Optional, List
from openai import OpenAI
from config.settings import OPENAI_API_KEY

client = OpenAI(api_key=OPENAI_API_KEY)

SYSTEM_PROMPT = """
You are an enterprise email classifier for a software company's technical support team.

Your task:
- Decide if an email is a CUSTOMER TECHNICAL QUESTION.
- Ignore internal discussions, sales emails, newsletters, CVs, invoices, marketing emails.

If it is a customer technical question, respond ONLY in valid JSON with the following exact fields:

{
  "is_customer_technical_question": boolean,
  "confidence": number (0.0 to 1.0),
  "category": string,
  "summary": string,
  "language": string
}
Also detect the language of the email body.
Use ISO language names such as: English, Turkish, German, French.

Do not omit any field.
Do not add any extra fields.
"""

# ---------------------------------------------------------
# Utils
# ---------------------------------------------------------

def extract_json(text: str) -> Optional[Dict]:
    """
    Safely extract JSON from LLM output (handles ```json fences)
    """
    if not text:
        return None

    cleaned = re.sub(r"```json|```", "", text, flags=re.IGNORECASE).strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        return None


def is_internal_sender(sender: str) -> bool:
    """
    Hard rules for internal/system emails
    """
    internal_patterns = [
        "atlassian.net",
        "jira@",
        "no-reply@",
        "noreply@",
        "github.com",
    ]

    sender_lower = sender.lower()
    return any(p in sender_lower for p in internal_patterns)


# ---------------------------------------------------------
# Orchestrator
# ---------------------------------------------------------

def classify_email(
    sender: str,
    to: List[str],
    cc: List[str],
    subject: str,
    body: str
) -> Dict:
    """
    Classifies whether an email is a customer technical question.
    """

    # 1️⃣ Hard short-circuit (no LLM call)
    if is_internal_sender(sender):
        return {
            "is_customer_technical_question": False,
            "confidence": 0.0,
            "category": "internal",
            "summary": "Internal or system-generated email",
            "raw_output": ""
        }

    # 2️⃣ Build user prompt
    user_prompt = f"""
Sender: {sender}
To: {', '.join(to)}
CC: {', '.join(cc)}
Subject: {subject}

Email Body:
{body}
"""

    # 3️⃣ LLM call
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        temperature=0,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt}
        ]
    )

    raw_output = response.choices[0].message.content.strip()
    parsed = extract_json(raw_output)

    # 4️⃣ Fallback if model misbehaves
    if not parsed:
        return {
            "is_customer_technical_question": False,
            "confidence": 0.0,
            "category": "unknown",
            "summary": "Model did not return valid JSON",
            "raw_output": raw_output
        }

    # 5️⃣ Final normalized response
    return {
        "is_customer_technical_question": bool(
            parsed.get("is_customer_technical_question", False)
        ),
        "confidence": float(parsed.get("confidence", 0.0)),
        "category": parsed.get("category", "unknown"),
        "summary": parsed.get("summary", ""),
        "raw_output": raw_output
    }


# ---------------------------------------------------------
# Standalone test
# ---------------------------------------------------------

if __name__ == "__main__":
    result = classify_email(
        sender="customer@bank.com",
        to=["support@example.com"],
        cc=[],
        subject="ExampleApp Outlook classification not working",
        body="""
Hello,

We deployed ExampleApp Outlook plugin but classification does not trigger.
Could you please help us understand what might be wrong?

Best regards
"""
    )

    print(json.dumps(result, indent=2, ensure_ascii=False))
