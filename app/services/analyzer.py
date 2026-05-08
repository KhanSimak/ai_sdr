from groq import Groq
import os
import json
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")
client = Groq(api_key=api_key)


def analyze_lead(message, history=None):
    try:
        prompt = f"""
You are a lead analyzer AI.

Your job:
- Understand the user's message
- Infer meaning (DO NOT rely on keywords)
- Classify the lead

Return ONLY valid JSON:

{{
  "budget": "low/medium/high/unknown",
  "interest": "low/medium/high",
  "intent": "exploring/interested/ready",
  "lead_type": "cold/warm/hot"
}}

Conversation history:
{history}

User message:
{message}
"""

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are a strict JSON generator."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2
        )

        output = response.choices[0].message.content.strip()

        print("RAW OUTPUT:", repr(output))

        data = json.loads(output)
        return data

    except Exception as e:
        print("Analyzer Error:", e)

        return {
            "budget": "unknown",
            "interest": "unknown",
            "intent": "exploring",
            "lead_type": "cold"
        }