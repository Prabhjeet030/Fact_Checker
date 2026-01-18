from tavily import TavilyClient
from groq import Groq
import json
import os

def verify_claim(claim):
    tavily = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])
    groq = Groq(api_key=os.environ["GROQ_API_KEY"])


    search_response = tavily.search(query=claim, max_results=2)
    results = search_response.get("results", [])

    context = "\n\n".join(
        f"Source: {r.get('url', 'N/A')}\nContent: {r.get('content', '')}"
        for r in results
    )

    prompt = f"""
Claim: {claim}

Context:
{context}

TASK:
Verify the claim.

STRICT RULES:
- Output MUST be valid JSON
- Output MUST have exactly these keys:
  {{
    "status": "Verified" | "Inaccurate" | "False",
    "explanation": "one sentence",
    "source": "URL or N/A"
  }}
- DO NOT add text outside JSON
"""

    response = groq.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    )

    try:
        data = json.loads(response.choices[0].message.content)
        return {
            "status": data.get("status", "Unknown"),
            "explanation": data.get("explanation", "No explanation returned"),
            "source": data.get("source", "N/A")
        }
    except Exception:
        return {
            "status": "Unknown",
            "explanation": "Verification failed",
            "source": "N/A"
        }
