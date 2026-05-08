from groq import Groq
import os
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def analyze_lead(message: str):
    message = message.lower()

    if any(word in message for word in ["price", "cost", "budget"]):
        budget = "medium"
    else:
        budget = "unknown"

    if any(word in message for word in ["interested", "need", "want"]):
        interest = "high"
    else:
        interest = "low"

    if any(word in message for word in ["buy", "start", "now", "book"]):
        intent = "ready"
    else:
        intent = "exploring"

    if intent == "ready" and interest == "high":
        lead_type = "hot"
    elif interest == "high":
        lead_type = "warm"
    else:
        lead_type = "cold"

    return {
        "budget": budget,
        "interest": interest,
        "intent": intent,
        "lead_type": lead_type
    }


def get_ai_reply(message, history_messages):

    messages = [
        {
            "role": "system",
            "content": "You are a smart sales assistant. Keep replies short, natural and ask 1 question."
        }
    ]

    for msg in history_messages:
        if msg.content is None:
            continue

        role = "user" if msg.sender == "user" else "assistant"

        messages.append({
            "role": role,
            "content": msg.content
        })

    messages.append({
        "role": "user",
        "content": message or "Hi"
    })

    response = client.chat.completions.create(
        model="meta-llama/llama-4-scout-17b-16e-instruct",
        messages=messages,
        temperature=0.7,
        max_tokens=150
    )

    return response.choices[0].message.content.strip()


def generate_followup_ai(history, lead_type="cold"):

    prompt = f"""
Lead type: {lead_type}

Conversation:
{history}

Write a short WhatsApp follow-up (1 line).
"""

    try:
        response = client.chat.completions.create(
            model="meta-llama/llama-4-scout-17b-16e-instruct",
            messages=[
                {"role": "system", "content": "You write short human follow-ups."},
                {"role": "user", "content": prompt}
            ],
        )

        return response.choices[0].message.content.strip()

    except Exception as e:
        print("Followup Error:", e)
        return "Hey, quick follow-up — still interested?"