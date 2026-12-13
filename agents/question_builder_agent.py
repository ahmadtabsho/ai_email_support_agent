from openai import OpenAI
from utils.prompts import QUESTION_BUILDER_PROMPT
from config.settings import OPENAI_MODEL

client = OpenAI()

def build_support_question(email_text: str) -> str:
    response = client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[
            {"role": "system", "content": QUESTION_BUILDER_PROMPT},
            {"role": "user", "content": email_text}
        ]
    )
    return response.choices[0].message.content.strip()
