import json
import os
from groq import Groq

def extract_claims(text):
    if not text:
        return []

    client = Groq(api_key=os.environ["GROQ_API_KEY"])


    prompt = """
You are an information extraction system.

TASK:
Extract up to 10 factual, verifiable claims from the text.

STRICT RULES:
- Output MUST be valid JSON
- Output MUST have EXACTLY this structure:
  {
    "claims": ["claim 1", "claim 2"]
  }
- Each claim must be one sentence
- Claims must include numbers, dates, prices, or statistics
- If no claims exist, return {"claims": []}
- DO NOT add extra keys
- DO NOT add explanations
- DO NOT add text outside JSON
"""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": prompt},
            {"role": "user", "content": text[:4000]}
        ],
        temperature=0
    )

    try:
        data = json.loads(response.choices[0].message.content)
        claims = data.get("claims", [])
        if isinstance(claims, list):
            return claims[:10]
    except Exception:
        pass

    return []
