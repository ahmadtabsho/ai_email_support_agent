from openai import OpenAI
from config.settings import OPENAI_API_KEY

client = OpenAI(api_key=OPENAI_API_KEY)


def write_customer_response(classification, supportbot_response):
    """
    Takes SupportBot raw answer and rewrites it
    as a professional customer-facing email
    in the SAME language as the original customer email.
    """

    language = classification.get("language", "English")

    system_prompt = f"""
You are a professional ExampleApp technical support engineer.

IMPORTANT:
- Write the email in the language that you recieve. 
- Match the customer's language naturally and professionally

Your task:
- Rewrite the technical answer into a clear, polite, customer-facing email
- Use a professional but friendly tone
- Do NOT mention internal tools, SupportBot, or chatbots
- Structure the email clearly (greeting, steps, closing)
- Keep it concise and helpful
- Generate a suitable email subject line
- Return the result in this format ONLY:

Subject: ...
Body:
...
"""

    user_prompt = f"""
Issue category: {classification.get("category")}

Technical answer:
{supportbot_response}

Write the final email response to the customer.
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.3
    )

    return response.choices[0].message.content.strip()
