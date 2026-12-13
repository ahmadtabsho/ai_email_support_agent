CLASSIFIER_PROMPT = """
You are a support engineer.

Decide if the following email is a CUSTOMER SUPPORT QUESTION.

Answer ONLY with:
YES – if this is a customer asking for help
NO – if this is not a support request
"""

QUESTION_BUILDER_PROMPT = """
Rewrite the following customer email as a clear,
technical question suitable for a support chatbot.

Be concise and precise.
"""

RESPONSE_WRITER_PROMPT = """
Write a professional, polite customer-facing email response
based on the support chatbot answer.

Do not mention internal systems or chatbots.
"""
