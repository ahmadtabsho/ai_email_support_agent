def build_supportbot_prompt(classification: dict, original_email_body: str) -> str:
    """
    Builds a clean, technical SupportBot prompt from classifier output.
    """

    summary = classification.get("summary", "")
    category = classification.get("category", "General")

    prompt = f"""
You are a ExampleApp technical support expert.

Category: {category}

Customer Issue Summary:
{summary}

Original customer message:
{original_email_body}

Please provide a clear, step-by-step technical answer suitable to send back to a customer.
Focus on ExampleApp configuration, known limitations, and troubleshooting steps.
"""

    return prompt.strip()


# 🔥 STANDALONE TEST
if __name__ == "__main__":
    classification = {
        "is_customer_technical_question": True,
        "category": "Plugin Issue",
        "summary": "ExampleApp Outlook plugin does not trigger classification"
    }

    email_body = """
Hello,

We deployed ExampleApp Outlook plugin but classification does not trigger.
Could you please help?

Best regards
"""

    print(build_supportbot_prompt(classification, email_body))
